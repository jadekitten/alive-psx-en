"""mipscc: C -> PS1 (R3000) flat binary. clang (IR only) + llvmlite MIPS backend + load-delay fix-up."""
import subprocess,re,struct,sys,os
os.environ['LLVMLITE_ENABLE_OPAQUE_POINTERS']='1'
import llvmlite; llvmlite.opaque_pointers_enabled=True
import llvmlite.binding as L
L.initialize_all_targets(); L.initialize_all_asmprinters()
try: L.initialize_all_asmparsers()
except Exception: L.initialize_native_asmparser()
CLANG=os.environ.get("CLANG",r"C:\Program Files\LLVM\bin\clang.exe")
def ir(src):
    r=subprocess.run([CLANG,'-cc1','-triple','mipsel-none-elf','-target-cpu','mips1','-target-abi','o32','-msoft-float','-mfloat-abi','soft','-ffreestanding','-fno-builtin','-O2','-Wall','-disable-llvm-passes','-emit-llvm',src,'-o','-'],capture_output=True,text=True)
    if r.returncode: raise SystemExit(r.stderr)
    if r.stderr: print(r.stderr)
    return r.stdout

L.set_option('','-disable-mips-delay-filler')
def clean(t):
    o=[]
    for l in t.split('\n'):
        if l.startswith('attributes ') or l.startswith('!') or 'llvm.lifetime' in l: continue
        l=re.sub(r', ![a-zA-Z_.]+ !\d+','',l); l=re.sub(r' #\d+','',l)
        l=re.sub(r'\b(getelementptr(?: inbounds)?) nuw(?: nusw)?',r'\1',l).replace('getelementptr nusw','getelementptr')
        l=re.sub(r'\btrunc (?:nuw |nsw )+','trunc ',l); l=re.sub(r'\b(zext|uitofp) nneg',r'\1',l); l=re.sub(r'\bicmp samesign',r'icmp',l); l=re.sub(r'\bor disjoint',r'or',l)
        o.append(l)
    return '\n'.join(o)
def asm(src,verbose=0):
    m=L.parse_assembly(clean(ir(src))); m.verify()
    tm=L.Target.from_triple('mipsel-none-elf').create_target_machine(cpu='mips1',features='+soft-float,+noabicalls',opt=2,reloc='static',codemodel='default')
    pb=L.create_pass_manager_builder(); pb.opt_level=2; pb.size_level=1; pb.loop_vectorize=False; pb.slp_vectorize=False
    pm=L.create_module_pass_manager(); pb.populate(pm); tm.add_analysis_passes(pm); pm.run(m)
    return tm.emit_assembly(m)
R={'zero':0,'at':1,'gp':28,'sp':29,'fp':30,'ra':31}
def reg(x): x=x[1:]; return R[x] if x in R else int(x)
def parse(a):
    """-> list of (section, kind, payload)"""
    out=[]; sec='text'
    for l in a.split('\n'):
        l=re.sub(r'\s#.*$','',l).strip()
        if not l or l[0]=='#': continue
        m=re.match(r'^([\w.$]+):',l)
        if m: out.append((sec,'label',m[1])); continue
        w=l.split(None,1); op=w[0]; arg=w[1] if len(w)>1 else ''
        if op[0]=='.':
            if op=='.text': sec='text'
            elif op in('.data','.rdata','.bss','.sdata','.sbss'): sec='data'
            elif op=='.section': sec='text' if arg.startswith('.text') else ('skip' if any(k in arg for k in('.mdebug','.note','.reginfo','.pdr','abiflags','.comment','addrsig')) else 'data')
            elif op in('.4byte','.word','.long'): out.append((sec,'word',arg))
            elif op in('.2byte','.half','.short'): out.append((sec,'half',arg))
            elif op=='.byte': out.append((sec,'byte',arg))
            elif op in('.asciz','.ascii'): out.append((sec,op[1:],arg))
            elif op in('.space','.zero'): out.append((sec,'space',int(arg.split(',')[0],0)))
            elif op in('.p2align','.align'): out.append((sec,'align',1<<int(arg.split(',')[0],0)))
            elif op in('.comm','.lcomm'): n,z,*al=arg.split(','); out+=[(sec,'align',int(al[0]) if al else 4),('data','label',n),('data','space',int(z))]
            elif op=='.local' or op.startswith('.cfi') or op in('.globl','.type','.size','.set','.ent','.end','.frame','.mask','.fmask','.file','.ident','.previous','.nan','.module','.abicalls','.addrsig','.addrsig_sym','.option','.weak','.hidden'): pass
            else: raise SystemExit('directive '+l)
            continue
        out.append((sec,'ins',(op,[x.strip() for x in arg.split(',')] if arg else [])))
    return out
LOAD={'lw','lh','lhu','lb','lbu','lwl','lwr'}
def uses(op,a):
    s=set()
    for i,x in enumerate(a):
        for r in re.findall(r'\$\w+',x):
            if i==0 and '(' not in x and op not in('sw','sh','sb','beq','bne','beqz','bnez','blez','bgtz','bltz','bgez','jr','jalr','mult','multu','div','divu','mtlo','mthi','swl','swr','lwl','lwr'): continue
            s.add(r)
    return s
def hazards(p):
    out=[]; 
    ins=lambda i:next((q[2] for q in p[i+1:] if q[1]=='ins'),None)
    for i,q in enumerate(p):
        out.append(q)
        if q[1]!='ins': continue
        op,a=q[2]
        if op in LOAD:
            n=ins(i)
            if n and a[0] in uses(*n): out.append((q[0],'ins',('nop',[])))
        if op in('mflo','mfhi'):
            nx=[z[2][0] for z in p[i+1:] if z[1]=='ins'][:2]
            if any(x in('mult','multu','div','divu') for x in nx): out+= [(q[0],'ins',('nop',[]))]*2
    return out
RF={'addu':33,'subu':35,'and':36,'or':37,'xor':38,'nor':39,'slt':42,'sltu':43,'add':32,'sub':34}
SH={'sll':0,'srl':2,'sra':3}; SV={'sllv':4,'srlv':6,'srav':7}
IM={'addiu':9,'slti':10,'sltiu':11,'andi':12,'ori':13,'xori':14,'addi':8}
MEM={'lb':32,'lh':33,'lwl':34,'lw':35,'lbu':36,'lhu':37,'lwr':38,'sb':40,'sh':41,'swl':42,'sw':43,'swr':46}
def build(src,base,syms,verbose=0,extra=''):
    p=hazards([q for q in parse(asm(src)+extra) if q[0]!='skip'])
    p=[q for q in p if q[0]=='text']+[('data','align',4)]+[q for q in p if q[0]=='data']
    lab=dict(syms)
    def size(q,pc):
        k,v=q[1],q[2]
        return {'label':0,'ins':4,'space':v if k=='space' else 0,'align':(-pc)%v if k=='align' else 0}.get(k) if k in('label','ins','space','align') else len(data(k,v,None))
    def ev(e):
        e=e.strip()
        m=re.match(r'^\(?([\w.$]+)\)?\s*([+-]\s*\w+)?$',e)
        if m and m[1] in lab: pass
        elif re.match(r'^-?(0x)?[0-9a-fA-F]+$',e): return int(e,0)
        return lab[m[1]]+(int(m[2].replace(' ',''),0) if m[2] else 0)
    def data(k,v,_):
        if k in('ascii','asciz'):
            b=eval('b'+v); return b+(b'\0' if k=='asciz' else b'')
        n={'word':4,'half':2,'byte':1}[k]
        return b''.join(((ev(x) if _ is not None else 0)&((1<<8*n)-1)).to_bytes(n,'little') for x in v.split(','))
    pc=base
    for q in p:
        if q[1]=='label': lab[q[2]]=pc
        pc+=size(q,pc)
    def val(x):
        m=re.match(r'^%(hi|lo)\((.*)\)$',x)
        if m: v=ev(m[2]); return ((v+0x8000)>>16)&0xffff if m[1]=='hi' else v&0xffff
        return ev(x)&0xffff
    out=bytearray(); pc=base
    for q in p:
        k,v=q[1],q[2]
        if k=='label': continue
        if k in('space','align'): out+=bytes(size(q,pc))
        elif k!='ins': out+=data(k,v,1)
        else:
            op,a=v
            br=lambda t:((ev(t)-pc-4)>>2)&0xffff
            if op=='nop': w=0
            elif op=='move': w=reg(a[1])<<21|reg(a[0])<<11|33
            elif op in('li',): 
                n=int(a[1],0); assert -32768<=n<65536; w=(9 if n<32768 else 13)<<26|reg(a[0])<<16|n&0xffff
            elif op in RF:
                if not a[2].startswith('$'): raise SystemExit(('imm rf',v))
                w=reg(a[1])<<21|reg(a[2])<<16|reg(a[0])<<11|RF[op]
            elif op=='negu': w=reg(a[1])<<16|reg(a[0])<<11|35
            elif op=='not': w=reg(a[1])<<21|reg(a[0])<<11|39
            elif op in SH and not a[2].startswith('$'): w=reg(a[1])<<16|reg(a[0])<<11|(int(a[2],0)&31)<<6|SH[op]
            elif op in SV or op in SH: w=reg(a[2])<<21|reg(a[1])<<16|reg(a[0])<<11|(SV.get(op) or SH[op]+4)
            elif op in IM: w=IM[op]<<26|reg(a[1])<<21|reg(a[0])<<16|val(a[2])
            elif op=='lui': w=15<<26|reg(a[0])<<16|val(a[1])
            elif op in MEM:
                m=re.match(r'^(.*)\((\$\w+)\)$',a[1]); w=MEM[op]<<26|reg(m[2])<<21|reg(a[0])<<16|(val(m[1]) if m[1] else 0)
            elif op in('mult','multu','div','divu'):
                a=a[-2:]; w=reg(a[0])<<21|reg(a[1])<<16|{'mult':24,'multu':25,'div':26,'divu':27}[op]
            elif op in('mflo','mfhi'): w=reg(a[0])<<11|{'mfhi':16,'mflo':18}[op]
            elif op=='jr': w=reg(a[0])<<21|8
            elif op=='jalr': w=reg(a[-1])<<21|31<<11|9
            elif op in('j','jal'): w=(2 if op=='j' else 3)<<26|(ev(a[0])>>2&0x3ffffff)
            elif op=='b': w=4<<26|br(a[0])
            elif op=='beq': w=4<<26|reg(a[0])<<21|reg(a[1])<<16|br(a[2])
            elif op=='bne': w=5<<26|reg(a[0])<<21|reg(a[1])<<16|br(a[2])
            elif op in('beqz','bnez','blez','bgtz'): w={'beqz':4,'bnez':5,'blez':6,'bgtz':7}[op]<<26|reg(a[0])<<21|br(a[1])
            elif op in('bltz','bgez'): w=1<<26|reg(a[0])<<21|(1 if op=='bgez' else 0)<<16|br(a[1])
            else: raise SystemExit(('op',v))
            out+=struct.pack('<I',w)
        pc=base+len(out)
    return bytes(out),{k:v for k,v in lab.items() if k not in syms}
if __name__=='__main__':
    c,lab=build(sys.argv[1],0x80200000,{'ext':0x80010000})
    from capstone import *
    for i in Cs(CS_ARCH_MIPS,CS_MODE_MIPS32|CS_MODE_LITTLE_ENDIAN).disasm(c,0x80200000): print('%x %s %s'%(i.address,i.mnemonic,i.op_str))
    print(lab,len(c))

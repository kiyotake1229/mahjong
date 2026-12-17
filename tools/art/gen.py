import subprocess,sys,os
B=os.path.expanduser('~/.cache/mj-art/');M=B+'models/'
def z(prompt,out,w,h,seed=1,steps=8,init=None,strength=None):
    a=[B+'sd/sd-cli','--diffusion-model',M+'zimage-q6.gguf','--llm',M+'qwen3-4b.gguf','--vae',M+'zimage-vae.safetensors','--cfg-scale','1.0','--steps',str(steps),'-W',str(w),'-H',str(h),'-s',str(seed),'--attn-type','flash','-p',prompt,'-o',out,'--disable-image-metadata']
    if init: a+=['-i',init,'--strength',str(strength)]
    return run(a,out)
def k(prompt,out,refs,w,h,seed=1,steps=4):
    a=[B+'sd/sd-cli','--diffusion-model',M+'klein-q8.gguf','--llm',M+'qwen3-4b.gguf','--vae',M+'flux2-vae.safetensors','--cfg-scale','1.0','--steps',str(steps),'-W',str(w),'-H',str(h),'-s',str(seed),'--attn-type','flash','-p',prompt,'-o',out,'--disable-image-metadata']
    for r in refs: a+=['-r',r]
    return run(a,out)
def run(a,out):
    r=subprocess.run(a,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,text=True,errors='replace')
    ok=r.returncode==0 and os.path.exists(out)
    print(('OK ' if ok else 'NG ')+out,[l for l in r.stdout.splitlines() if 'taking' in l or 'completed' in l or 'ERROR' in l][-3:],flush=True)
    if not ok: print(r.stdout[-1500:],flush=True)
    return ok

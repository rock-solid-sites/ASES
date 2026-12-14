let a,b;
export function put_a(x){a=x;return x;}
export function put_b(x){b=x;return x;}
export function take_a(){const v=a;a=-1;return v;}
export function take_b(){const v=b;b=-1;return v;}
export function fail_b(){throw new Error("probe_failure");}
export function mystery(){const v=a;a=-1;return v;}
export function observe(name,g,h,rev,ia,ib,x,f){
  a=ia;b=ib;let kind="ok",p=0,q=0;
  try{[p,q]=f();}catch(e){if(e.message!=="probe_failure")throw e;kind="fail";}
  console.log("OBS",name,g,h,rev,ia,ib,x,kind,p,q,a,b);
}

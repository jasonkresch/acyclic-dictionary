function unpack(bytes){
 const v=new DataView(bytes.buffer,bytes.byteOffset,bytes.byteLength);
 let at=0;const next=()=>{const n=v.getUint32(at,true);at+=4;const a=bytes.subarray(at,at+n);at+=n;return a};
 const obj=()=>JSON.parse(new TextDecoder().decode(next()));
 const packed=()=>{let col=next(),j=0;return ()=>{let x=0,b,s=0;do{b=col[j++];x|=(b&127)<<s;s+=7}while(b&128);return x}};
 const first=()=>{const read=packed();let fresh=0;return ()=>{let a=read();return a?a-1:fresh++}};
 const result=obj(),names=obj(),number=packed(),c=first(),g=first(),flags=next(),unknown=packed(),ids=next();
 const hex=Array.from({length:256},(_,n)=>n.toString(16).padStart(2,'0'));
 result.entries=names.map((spelling,i)=>{
    const label=spelling.toLowerCase().replaceAll(' ','_')+'_s'+number(),f=flags[i];
    let id='';for(let k=i*10;k<i*10+10;k++)id+=hex[ids[k]];
    return [label,spelling,f&7,c(),(f>>3)&1,unknown(),(f>>4)&1,id,1,g()]
 });
 result.concepts=obj();const gs=obj(),counts=packed(),gap=packed(),size=packed(),method=packed(),ref=packed(),extra=obj();
 let skip=0;
 for(let row of gs){
    const n=counts(),tokens=[];let b=0;
    for(let k=0;k<n;k++){
        const d=gap(),a=b+((d&1)?-((d+1)>>1):d>>1);b=a+size();
        const m=method(),refs=[];for(let h=0;h<(m>>5);h++)refs.push(ref());
        const rec=[a,b,refs,m&15];if(m&16)rec.push(...extra[skip++]);tokens.push(rec)
    }
    row.push(tokens)
 }
 if(at!==bytes.length||skip!==extra.length)throw Error('Incomplete dictionary');
 result.glosses=gs;return result
}

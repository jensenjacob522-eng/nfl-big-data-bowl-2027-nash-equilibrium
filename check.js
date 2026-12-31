const assert=require('node:assert/strict')
const html=require('fs').readFileSync('dashboard.html','utf8')
const elements={}
const document={createElement:()=>({innerHTML:''}),getElementById:id=>elements[id]??={value:'',add(x){this.value ||= x.value},append(){}}}
class Option{constructor(label,value){this.value=value}}
eval(html.split('<script>')[1].split('</script>')[0]+ `
console.log($('eq').innerHTML,$('live0').innerHTML,$('live1').innerHTML)
assert.equal(keys.length,18)
for(const tier of Object.keys(tiers))for(const k of keys){
 $('tier').value=tier
 $('bucket').value=k
 for(const t of ['League',...Object.keys(data['All eligible plays'].views['All matched'].teams)]){
 $('team').value=t;render()
 const r=data[k].views[tier],s=r.solution
 if(!s)continue
 for(let i=0;i<2;i++){
 const m=r.cells.map(c=>c.mean)
 assert(gap(m,s.value,i,i?s.q[0]:s.p[0])<1e-9)
 if(t!=='League'&&!r.teams[t]?.[2*i+1])continue
 for(const x of [0,0.3,1]){
 $('slider'+i).value=x;$('slider'+i).oninput()
 assert(!/NaN|undefined/.test($('live'+i).innerHTML))
 }
 }
 }
}
assert.equal(gap([1,-1,-1,1],0,0,.75),.5)
assert.equal(gap([1,-1,-1,1],0,1,.25),.5)
`)

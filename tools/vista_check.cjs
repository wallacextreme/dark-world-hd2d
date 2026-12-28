const fs=require('fs'),vm=require('vm'),assert=require('assert');
const root="tools/qa_screenshots/vista/";
const html=fs.readFileSync(root+'atlas.html','utf8');
const source=html.split('<script>')[1].split('</script>')[0];
const element=()=>({style:{},children:[],appendChild(e){this.children.push(e)},setAttribute(k,v){this[k]=v},add(e){this.children.push(e)}});
const nodes={};const document={getElementById(id){return nodes[id]??=element()},createElement:element,querySelectorAll:()=>[]};
vm.runInNewContext(source,{document,Option:function(t,k){this.value=k}});
assert.equal(nodes.menu.children.length,10);
for(let i=0;i<10;i++){
 nodes.menu.children[i].onclick();assert.equal(nodes.left.src,nodes.prev.src);assert.equal(nodes.right.src,nodes.next.src);
 for(const [key,tag] of [['prev','antes'],['next','depois']])assert(Buffer.from(nodes[key].src.split(',')[1],'base64').equals(fs.readFileSync(root+tag+'_'+i+'.png')));
}
for(let opt of nodes.choice.children){nodes.choice.onchange({target:opt});assert(nodes.study.src.startsWith('data:image/'))}
for(let value of [0,25,50,75,100]){nodes.mix.oninput({target:{value}});assert.equal(nodes.line.style.left,value+'%')}
console.log('OK',nodes.menu.children.length,'maps,',nodes.choice.children.length,'refs, slider');

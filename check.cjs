// Node.js 20+，在本地检查页面计算和导出文件。
const fs = require('node:fs')
const path = require('node:path')
const assert = require('node:assert/strict')
const vm = require('node:vm')
const html = fs.readFileSync(path.join(__dirname, 'index.html'), 'utf8')
const content = html.split('<script id="logic-ops">')
const app = content.slice(1).join('<script id="logic-ops">').split('</script>')[0]
const nodes = {}
let saved
const document = {
  body:{classList:{remove(){}}},
  addEventListener(){},
  createElement(){return {click(){}}},
  getElementById(id){
    return nodes[id] ??= {innerHTML:'',value:'',outerHTML:content[0].split('<body>')[1],showModal(){}}
  }
}
const window = {scrollTo(){}}
const url = {createObjectURL(x){saved=x;return 'blob:test'},revokeObjectURL(){}}
const ctx={document,window,innerWidth:1440,Blob,Response,DecompressionStream,TextEncoder,atob,URL:url,setTimeout(){}}
const checkFields=(...ids)=>{
  for (const id of ids){
    const value=nodes[id].innerHTML
    assert.doesNotMatch(value,/NaN|undefined|Infinity/)
    for(const [,handler] of value.matchAll(/on(?:change|click|input)="([^"]+)"/g))new vm.Script(handler)
  }
}
async function verify(){
  await vm.runInNewContext(app,ctx)
  const {go,render,update,S,method,exportNow,exportPackage}=window
  const tables=JSON.parse(require('node:zlib').gunzipSync(Buffer.from(app.match(/atob\('([A-Za-z0-9+=/]+)'\)/)[1],'base64')))
  const rows=k=>tables[k].slice(1)
  for(const width of [1440,1140,390]){
    ctx.innerWidth=width
    for(const j of [2]){
      go(j);method();checkFields('view','title','nav','bar','modal')
      assert.equal(nodes.view.innerHTML.split('class="metric"').length,5)
      go(j,1);checkFields('inputs','out');assert.ok(!nodes.exportBtn.disabled,nodes.out.innerHTML)
      go(j,2);checkFields('records')
      for(let key of Object.keys(tables).filter(k=>k.startsWith('0'+(j+1)+'_'))){
        window.sheetKey=key;window.records();checkFields('records');exportNow()
        assert.equal((await saved.text()).split('\r\n').length,tables[key].length,key)
      }
    }
  }
  go(2)
  for(let i=0;i<27;i++){update('scene',i);checkFields('view')}
  go(2,1);window.sendPlan();assert.equal((await saved.text()).split('\r\n').length,5)
  exportPackage()
  const file=Buffer.from(await saved.arrayBuffer())
  assert.equal(file.readUInt32LE(file.length-22),0x06054b50)
  if(process.argv[2])fs.writeFileSync(process.argv[2],file)
  console.log('PASS | 新能源车直播投放 · 试算、筛选及导出')
}
verify().catch(error=>{console.error(error);process.exitCode=1})

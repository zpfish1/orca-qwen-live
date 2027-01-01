import {spawn,execFile} from 'node:child_process'
import {homedir} from 'node:os'
import {promisify} from 'node:util'
import {createInterface} from 'node:readline'
import {readFileSync,writeFileSync,mkdirSync} from 'node:fs'
import {join,dirname} from 'node:path'
import {fileURLToPath} from 'node:url'
const plugin=dirname(fileURLToPath(import.meta.url))
const {cli,home,py}=JSON.parse(readFileSync(join(plugin,'runtime.json'),'utf8'))
const run=promisify(execFile), script=join(plugin,'live.py')
const env={...process.env,PYTHONUTF8:'1',PYTHONIOENCODING:'utf-8',ORCA_LIVE_CLI:cli,ORCA_LIVE_ROOT:home}
const opts={cwd:home,env,windowsHide:true,timeout:15000,maxBuffer:4194304}
const dir=join(process.env.LOCALAPPDATA||homedir(),'OrcaLive'),file=join(dir,'chats.json')
const names={codex:'Codex',antigravity:'Antigravity',hermes:'Hermes'}
let cache={}
try{cache=JSON.parse(readFileSync(file,'utf8'))}catch{}
function remember(workspace,name,id){
 cache[workspace]??={}
 cache[workspace][name]=id
 mkdirSync(dir,{recursive:true,mode:0o700})
 writeFileSync(file,JSON.stringify(cache),{mode:0o600})
}
async function agent(...args){
 const {stdout}=await run(cli,['agent',...args,'--environment','local','--json'],opts)
 return JSON.parse(stdout).result
}
let child,timer,state={phase:'待机'},targets=[],available=[]
function stop(msg='已挂断'){
 clearTimeout(timer)
 const old=child;child=null
 if(old)old.kill()
 state={phase:msg}
}
function beat(){clearTimeout(timer);if(child)timer=setTimeout(()=>stop('面板已断开'),6000)}
export function deactivate(){stop()}
export default function activate(orca){
 orca.commands.register('showLive',async()=>{await run(cli,['plugin','open','local.orca-live'],opts)})
 const context=async()=> (await orca.host.call('workspace.readContext',{}))?.workspaceId||''
 let workspace='',last=0
 async function sync(force=false){
  const w=await context()
  if(w===workspace&&!force&&Date.now()-last<7000)return
  const listing=await agent('list')
  if(force||!available.length)available=(await agent('installed')).agents.map(a=>a.id).filter(n=>Object.hasOwn(names,n))
  const chats=listing.agents.filter(a=>w&&a.worktreeId===w&&a.kind==='chat'&&a.hostId==='local'&&available.includes(a.agent))
  const next=chats.map(a=>({id:a.orcaSessionId,name:a.agent,label:[names[a.agent],a.repo,a.title].filter(Boolean).join(' · ').slice(0,100)}))
  for(const name of available){
   const id=cache[w]?.[name]
   if(!id||next.some(a=>a.name===name)||listing.agents.some(a=>a.orcaSessionId===id))continue
   try{
    const h=await agent('read','orca_session_id:'+id,'--limit','1')
    if(h.agent===name&&h.kind==='chat'&&h.orcaSessionId===id)next.push({id,name,label:names[name]+' · 新对话'})
   }catch{}
  }
  if(w!==await context())throw Error('项目已变化')
  workspace=w;last=Date.now();targets=next
 }
 const allowed=id=>id==='voice'||targets.some(t=>t.id===id)
 async function route(p,patch){
  const routes={}
  let ok=false
  try{
   await sync(true)
   const w=state.workspace
   if(p!==child||!state.id||!w||workspace!==w||!Array.isArray(patch.names)||!patch.names.length)throw Error()
   for(const name of new Set(patch.names)){
    if(!available.includes(name)||p!==child||w!==await context())throw Error()
    const choices=targets.filter(t=>t.name===name)
    const selected=choices.find(t=>t.id===state.id)
    if(choices.length>1&&!selected)throw Error()
    let id=selected?.id||choices[0]?.id
    if(!id){
     const r=await agent('launch','--agent',name,'--worktree','id:'+w,'--surface','chat')
     if(r.worktreeId!==w||r.outcome?.kind!=='structured'||!r.outcome.sessionId)throw Error()
     id=r.outcome.sessionId
     remember(w,name,id);last=0
    }
    routes[name]=id
   }
   ok=w===await context()&&p===child
  }catch{}
  if(child===p)p.stdin.write(JSON.stringify({op:ok?'verified':'blocked',id:patch.verify,routes})+'\n')
 }
 orca.panels.handle('info',async()=>{
  await sync(true)
  const ready=await run(py,['-B',script,'check'],opts).then(r=>r.stdout.trim()==='ready',()=>false)
  return {targets,available,ready,focused:!!workspace}
 })
 orca.panels.handle('control',async({op,id,mode})=>{
  if(op==='stop')stop()
  if(op==='start'&&!child){
   await sync(true)
   if(id&&(!workspace||!allowed(id)||workspace!==await context()))throw Error('项目已变化，请刷新会话')
   if(child)throw Error('已开始')
   state={phase:'连接中',id,workspace,mode:id&&['read','all'].includes(mode)?mode:'manual'}
   const config=id?JSON.stringify({agents:available,workspace,selected:id,default:targets.find(t=>t.id===id)?.name||''}):''
   const p=child=spawn(py,['-B',script,'call',config,state.mode],{cwd:home,env,windowsHide:true,stdio:['pipe','pipe','ignore']})
   p.stdin.on('error',()=>{})
   createInterface({input:p.stdout}).on('line',line=>{
    if(child!==p)return
    try{
     const patch=JSON.parse(line)
     if(patch.verify)void route(p,patch)
     else {
      if(patch.trace)console.log('voice',patch.trace)
      Object.assign(state,patch)
     }
    }catch{}
   })
   p.once('error',()=>{if(child===p)stop('无法启动本机语音服务')})
   p.once('exit',()=>{if(child===p)stop(state.error||'通话已结束')})
  }
  if(child&&['mute','unmute','interrupt','read','summary','accept','reject'].includes(op))
   child.stdin.write(JSON.stringify({op,id})+'\n')
  if(op==='poll'){
   if(child&&state.id&&await context()!==state.workspace)stop('项目已切换，通话已结束')
   await sync()
  }
  if(op!=='observe')beat()
  return {...state,workspace,running:!!child,targets,available,focused:!!workspace}
 })
}

const chatEl = document.getElementById('chat')
const msgInput = document.getElementById('message')
const sendBtn = document.getElementById('send')
const downloadBtn = document.getElementById('download')

let history = []

function appendMessage(role, text){
  const div = document.createElement('div')
  div.className = 'msg ' + (role === 'user' ? 'user' : 'kelly')
  div.textContent = text
  chatEl.appendChild(div)
  chatEl.scrollTop = chatEl.scrollHeight
}

async function send(){
  const text = msgInput.value.trim()
  if(!text) return
  appendMessage('user', text)
  msgInput.value = ''
  // show typing indicator
  const typing = document.createElement('div')
  typing.className = 'msg kelly'
  typing.textContent = 'Kelly is thinking…'
  chatEl.appendChild(typing)
  chatEl.scrollTop = chatEl.scrollHeight

  try{
    const resp = await fetch('/api/chat', {
      method: 'POST',
      headers: {'Content-Type':'application/json'},
      body: JSON.stringify({message: text, history})
    })
    const data = await resp.json()
    chatEl.removeChild(typing)
    if(data.reply){
      appendMessage('kelly', data.reply)
      // update history with last two turns
      history.push({role:'user', content:text})
      history.push({role:'assistant', content:data.reply})
    } else if(data.error){
      appendMessage('kelly', 'Error: ' + data.error)
    }
  }catch(e){
    chatEl.removeChild(typing)
    appendMessage('kelly', 'Network error — try again.')
  }
}

sendBtn.addEventListener('click', send)
msgInput.addEventListener('keydown', (e)=>{ if(e.key === 'Enter' && !e.shiftKey){ e.preventDefault(); send() } })

downloadBtn.addEventListener('click', ()=>{
  let txt = ''
  for(const m of history){
    txt += (m.role === 'user' ? 'User:\n' : 'Kelly:\n') + m.content + '\n\n'
  }
  const blob = new Blob([txt], {type:'text/plain;charset=utf-8'})
  const url = URL.createObjectURL(blob)
  const a = document.createElement('a')
  a.href = url
  a.download = 'kelly_conversation.txt'
  a.click()
  URL.revokeObjectURL(url)
})

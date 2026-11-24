const reflections = [
  {id:'shepherd',category:'faith',label:'Faith',title:'Rest in the Shepherd’s care',description:'A reflection on Psalm 23 and the quiet confidence of being led by God.',verse:'The LORD is my shepherd; I shall not want.',reference:'Psalm 23:1 · KJV',paragraphs:['Psalm 23 begins with relationship, before it speaks of provision. David does not simply call the Lord a shepherd. He calls Him “my shepherd.” There is something deeply personal in that trust.','You may not know every turn ahead. But you can pause, bring your worries to God, and ask Him to lead your next step. Rest does not require having every answer. It can begin with remembering whose care you are in.','Today, take a quiet moment to pray: Lord, help me recognize Your guidance. Teach me to trust Your care in the places where I feel uncertain.']},
  {id:'worship',category:'worship',label:'Worship',title:'A song in the ordinary',description:'Making room for worship beyond a Sunday gathering.',verse:'O come, let us sing unto the LORD: let us make a joyful noise to the rock of our salvation.',reference:'Psalm 95:1 · KJV',paragraphs:['Worship can shape the way we enter an ordinary day. A song on the drive to work. A quiet word of thanks while preparing a meal. A moment of prayer before the house wakes up.','These small pauses are invitations to remember God’s goodness. We do not need a stage or a perfect voice to turn our attention toward Him.','Choose one ordinary moment today and make it a moment of gratitude. What can you thank God for, right where you are?']},
  {id:'kindness',category:'everyday',label:'Everyday life',title:'Love in the next small step',description:'The simple ways kindness can become part of your daily mission.',verse:'Let all your things be done with charity.',reference:'1 Corinthians 16:14 · KJV',paragraphs:['Living on mission can begin close to home. Listening without rushing. Offering practical help. Speaking gently when a conversation becomes difficult.','Love becomes visible through choices. Sometimes the next faithful step is not a large plan; it is the person in front of us.','Ask God to help you notice someone you can encourage today. Then take one simple, thoughtful step toward them.']}
];
const menu = document.querySelector('.menu-toggle');
const nav = document.querySelector('#navigation');
menu.addEventListener('click',()=>{const open=menu.getAttribute('aria-expanded')!=='true';menu.setAttribute('aria-expanded',String(open));nav.classList.toggle('open',open)});
nav.addEventListener('click',e=>{if(e.target.closest('a')){nav.classList.remove('open');menu.setAttribute('aria-expanded','false')}});
document.querySelector('#year').textContent=new Date().getFullYear();
const dialog=document.querySelector('#reader'), reader=document.querySelector('#reader-content');
function showDialog(){dialog.showModal();dialog.querySelector('.dialog-close').focus()}
document.querySelector('.dialog-close').addEventListener('click',()=>dialog.close());
dialog.addEventListener('click',e=>{if(e.target===dialog){const r=dialog.getBoundingClientRect();if(e.clientX<r.left||e.clientX>r.right||e.clientY<r.top||e.clientY>r.bottom)dialog.close()}});
function render(filter='all'){
  const root=document.querySelector('#reflection-list');root.replaceChildren();
  reflections.filter(r=>filter==='all'||r.category===filter).forEach(r=>{
    const card=document.createElement('article');card.className='reflection-card';
    const tag=document.createElement('span');tag.className='tag';tag.textContent=r.label;
    const title=document.createElement('h3');title.textContent=r.title;
    const desc=document.createElement('p');desc.textContent=r.description;
    const btn=document.createElement('button');btn.textContent='Read reflection';btn.dataset.reflection=r.id;
    card.append(tag,title,desc,btn);root.append(card);
  });
}
document.addEventListener('click',e=>{
  const filter=e.target.closest('[data-filter]');
  if(filter){document.querySelectorAll('[data-filter]').forEach(b=>{b.classList.toggle('active',b===filter);b.setAttribute('aria-pressed',String(b===filter))});render(filter.dataset.filter)}
  const link=e.target.closest('[data-reflection]');if(!link)return;
  const r=reflections.find(x=>x.id===link.dataset.reflection);if(!r)return;
  reader.replaceChildren();
  [['p','eyebrow','OPENING REFLECTION · '+r.label.toUpperCase()],['h2','',r.title],['blockquote','',r.verse],['p','verse',r.reference],...r.paragraphs.map(t=>['p','',t])].forEach(([tag,cls,text])=>{const el=document.createElement(tag);el.className=cls;el.textContent=text;reader.append(el)});
  showDialog();
});
document.querySelector('#privacy-open').addEventListener('click',()=>{
  reader.innerHTML='<p class="eyebrow">YOUR MESSAGE</p><h2>Privacy details</h2><p>This form stores your name, email address, topic, message, consent timestamp, and submission date for ministry correspondence. Messages are not displayed publicly. No newsletter subscription or payment is created.</p><p>Use this same form to request access to or deletion of a previous message. Avoid including financial, medical, or other sensitive details. This website uses no analytics or advertising cookies.</p><p>The site owner must publish their contact details, retention period, and any additional privacy disclosures before a public launch.</p>';
  showDialog();
});
const form=document.querySelector('#contact-form'),status=document.querySelector('#form-status');
document.querySelector('#collection-inquiry').addEventListener('click',()=>{form.elements.topic.value='collection';document.querySelector('#connect').scrollIntoView({behavior:matchMedia('(prefers-reduced-motion: reduce)').matches?'instant':'smooth'});form.elements.message.focus({preventScroll:true})});
form.addEventListener('submit',async e=>{
  e.preventDefault();if(!form.reportValidity())return;
  const button=form.querySelector('[type=submit]');button.disabled=true;status.textContent='Sending your message…';
  const data=Object.fromEntries(new FormData(form));data.consent=form.elements.consent.checked;
  try{
    const res=await fetch('/api/contact',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(data)});
    if(!res.ok){if(res.status===429)throw new Error('Please wait a few minutes before sending another message.');throw new Error('Your message could not be sent. Please try again later.')}
    status.textContent='Thank you. Your message has been received.';form.reset();
  }catch(err){status.textContent=err instanceof TypeError?'Unable to connect. Please try again later.':err.message}
  finally{button.disabled=false}
});
render();

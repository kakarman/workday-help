const shareButton=document.querySelector('[data-share-guide]');
const shareStatus=document.querySelector('[data-share-status]');
async function copyGuideUrl(){
 if(navigator.clipboard&&window.isSecureContext){await navigator.clipboard.writeText(window.location.href);return}
 const field=document.createElement('textarea');field.value=window.location.href;field.setAttribute('readonly','');field.style.position='fixed';field.style.opacity='0';document.body.appendChild(field);field.select();const copied=document.execCommand('copy');field.remove();if(!copied)throw new Error('copy failed')
}
if(shareButton)shareButton.addEventListener('click',async()=>{
 const description=document.querySelector('meta[name="description"]')?.content||'';
 try{
  if(navigator.share){await navigator.share({title:document.title,text:description,url:window.location.href});shareStatus.textContent='공유가 완료됐어요.'}
  else{await copyGuideUrl();shareStatus.textContent='글 주소를 복사했어요.'}
 }catch(error){
  if(error&&error.name==='AbortError'){shareStatus.textContent='공유를 취소했어요.';return}
  try{await copyGuideUrl();shareStatus.textContent='글 주소를 복사했어요.'}catch{shareStatus.textContent='주소를 복사하지 못했어요. 브라우저 주소를 직접 복사해 주세요.'}
 }
});
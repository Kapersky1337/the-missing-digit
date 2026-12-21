const restore = document.querySelector<HTMLButtonElement>("#restore")!
const caption = document.querySelector<HTMLElement>("#caption")!
const copyLink = document.querySelector<HTMLButtonElement>("#copy")!
restore.onclick = () => {
 const reveal=restore.getAttribute("aria-pressed")!=="true"
 restore.setAttribute("aria-pressed",String(reveal))
 restore.textContent=reveal?"Show the CSV values":"Reveal the missing digit"
 document.querySelectorAll<HTMLElement>("[data-digit]").forEach(d=>d.textContent=reveal?d.dataset.digit!:"?")
 caption.textContent=reveal?"API · Select either number to see its full record.":"CSV · The question mark shows where the number ends early."
}
copyLink.onclick=async()=>{
 const url="https://kapersky1337.github.io/the-missing-digit/"
 try {await navigator.clipboard.writeText(url);copyLink.textContent="Link copied";setTimeout(()=>copyLink.textContent="Copy story link",2000)}
 catch {window.prompt("Copy the story link",url)}
}

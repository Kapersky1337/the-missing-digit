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

type RecordRow = [string, string, string, 0 | 1 | 2]
const rows: RecordRow[] = JSON.parse(document.getElementById("rows")!.textContent!)
const slider = document.querySelector<HTMLInputElement>("#row")!
const marks = document.getElementById("marks")!
const objectLink = document.querySelector<HTMLAnchorElement>("#object")!
const colors = ["bg-[#aa401b]", "bg-[#274954]", "bg-[#c6baa6]"]
let current = 0
function selectRow(index: number) {
 const [id, title, name] = rows[index]
 marks.children[current].removeAttribute("data-current")
 marks.children[index].setAttribute("data-current", "")
 current = index
 slider.value = String(index + 1)
 slider.setAttribute("aria-valuetext", (index + 1) + " of " + rows.length + ", " + name)
 document.getElementById("number")!.textContent = (index + 1) + " / " + rows.length
 document.getElementById("credit")!.textContent = name
 document.getElementById("title")!.textContent = title
 objectLink.textContent = "Object " + id + " ↗"
 objectLink.href = "https://www.metmuseum.org/art/collection/search/" + id
}
rows.forEach((row, index) => {
 const mark = document.createElement("i")
 mark.className = colors[row[3]]
 mark.dataset.kind = String(row[3])
 mark.onclick = () => selectRow(index)
 marks.append(mark)
})
slider.oninput = () => selectRow(slider.valueAsNumber - 1)
selectRow(0)

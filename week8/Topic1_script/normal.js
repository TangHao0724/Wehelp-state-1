alert("這是alert");

function createBox() {
    const box = document.createElement("div");
    box.classList.add("normal");
    box.innerText = "這是normal box";
    return box;
}


for (let i = 0; i < 5; i++) {
    const body = document.body;
    const box  = createBox();
    body.appendChild(box);
}   
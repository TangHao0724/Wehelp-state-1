alert("這是defer alert");

function createBox() {
    const box = document.createElement("div");
    box.classList.add("defer");
    box.innerText = "這是defer box";
    return box;
}


for (let i = 0; i < 5; i++) {
    const body = document.body;
    const box  = createBox();
    body.appendChild(box);
}   

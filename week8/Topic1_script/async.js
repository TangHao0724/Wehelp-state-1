alert("這是async alert");

function createBox() {
    const box = document.createElement("div");
    box.classList.add("async");
    box.innerText = "這是async box";
    return box;
}


for (let i = 0; i < 5; i++) {
    const body = document.body;
    const box  = createBox();
    body.appendChild(box);
}   

async function fg() {
    try {
        const response = await fetch('https://www.google.com/');
        const html = await response.text();
        console.log(html);
    } catch (error) {
        console.error('Fetch 失敗:', error);
    }
    try {
        const response = await fetch('https://cwpeng.github.io/test/assignment-3-1');
        const html = await response.text();
        console.log(html);
    } catch (error) {
        console.error('Fetch 失敗:', error);
    }
} 
fg();
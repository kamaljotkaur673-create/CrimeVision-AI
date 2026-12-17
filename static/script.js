// Three.js 3D Cyber-Forensic Wireframe Sphere
const scene = new THREE.Scene();
const camera = new THREE.PerspectiveCamera(75, window.innerWidth / window.innerHeight, 0.1, 1000);
const renderer = new THREE.WebGLRenderer({ canvas: document.getElementById('bg-canvas'), alpha: true });
renderer.setSize(window.innerWidth, window.innerHeight);

const geometry = new THREE.IcosahedronGeometry(12, 2);
const material = new THREE.MeshBasicMaterial({ color: 0x38bdf8, wireframe: true, transparent: true, opacity: 0.18 });
const sphere = new THREE.Mesh(geometry, material);
scene.add(sphere);
camera.position.z = 22;

function animate() {
    requestAnimationFrame(animate);
    sphere.rotation.x += 0.0015;
    sphere.rotation.y += 0.0025;
    renderer.render(scene, camera);
}
animate();

// Markdown (**bold**) ko clean HTML mein badalne ka function
function formatAIResponse(text) {
    return text
        .replace(/\*\*(.*?)\*\*/g, '<strong style="color: #38bdf8;">$1</strong>')
        .replace(/\n/g, '<br>');
}

// Live File Preview
function previewFile() {
    const file = document.getElementById('evidenceFile').files[0];
    const previewContainer = document.getElementById('preview-container');
    const imgPreview = document.getElementById('image-preview');
    const fileNameDisplay = document.getElementById('file-name-display');

    if (file) {
        previewContainer.style.display = 'block';
        fileNameDisplay.innerText = "LOADED EVIDENCE: " + file.name;
        if (file.type.startsWith('image/')) {
            imgPreview.style.display = 'inline-block';
            imgPreview.src = URL.createObjectURL(file);
        } else {
            imgPreview.style.display = 'none';
        }
    }
}

// Analyze Evidence API Call
async function uploadEvidence() {
    const fileInput = document.getElementById('evidenceFile');
    const output = document.getElementById('output');
    if (!fileInput.files.length) return alert("Please select an evidence file first!");

    output.innerHTML = "🔄 [SYSTEM] Extracting features & running Multimodal AI forensic scan... Please wait...";
    const formData = new FormData();
    formData.append('file', fileInput.files[0]);

    const res = await fetch('/analyze', { method: 'POST', body: formData });
    const data = await res.json();
    if (data.result) {
        output.innerHTML = formatAIResponse(data.result);
    } else {
        output.innerText = "❌ Error: " + data.error;
    }
}

// Investigator Query API Call
async function askAI() {
    const question = document.getElementById('queryInput').value;
    const chatOutput = document.getElementById('chat-output');
    if (!question) return;

    chatOutput.innerHTML = "🔄 Analyzing case files...";
    const res = await fetch('/ask', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ question })
    });
    const data = await res.json();
    chatOutput.innerHTML = formatAIResponse(data.answer);
}

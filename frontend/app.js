const API_URL = 'http://127.0.0.1:5000';

async function checkHealth() {
  const statusBadge = document.getElementById('systemStatus');
  try {
    const res = await fetch(`${API_URL}/health`);
    const data = await res.json();
    if (data.status === 'online') {
      statusBadge.innerHTML = `<i class="fas fa-circle" style="color:#4caf50;"></i> System Online (Block: ${data.blockNumber})`;
    } else {
      statusBadge.innerHTML = `<i class="fas fa-exclamation-triangle" style="color:orange;"></i> Offline`;
    }
  } catch (e) {
    statusBadge.innerHTML = `<i class="fas fa-times-circle" style="color:red;"></i> Connection Failed`;
  }
}
window.onload = checkHealth;

// 1. ADD IDENTITY (Push to Array)
async function createIdentity() {
  await submitIdentityForm('identity', 'POST', 'Identity Added');
}

// 2. UPDATE (Update Index 0 for simplicity, or we can expand UI later)
async function updateIdentity() {
  // We default to updating the 1st identity (Index 0) for this simple UI
  if(!confirm("Update identity at Index 0?")) return;
  await submitIdentityForm('update_identity', 'POST', 'Identity Updated');
}

async function submitIdentityForm(endpoint, method, successMsg) {
  const name = document.getElementById('name').value;
  const email = document.getElementById('email').value;
  const metadata = document.getElementById('metadata').value;
  const statusDiv = document.getElementById('status');
  const submitBtn = document.getElementById('submitBtn');

  if (!name || !email) { alert("Please enter Name and Email"); return; }

  submitBtn.disabled = true;
  statusDiv.innerText = "Processing...";
  statusDiv.style.color = "blue";

  try {
    const response = await fetch(`${API_URL}/${endpoint}`, {
      method: method,
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ name, email, metadata, index: 0 }) // Default index 0
    });

    const result = await response.json();

    if (response.ok) {
      statusDiv.innerText = `Success! ${successMsg}`;
      statusDiv.style.color = "green";
      
      if(result.transactionHash) {
        let qrSrc = "";
        if (result.qrCodePath) {
          const fileName = result.qrCodePath.split(/[/\\]/).pop();
          qrSrc = `${API_URL}/qr/${fileName}`;
        }
        openModal(result.transactionHash, result.dataHash || "Updated", qrSrc);
      }
    } else {
      throw new Error(result.error || "Backend Error");
    }
  } catch (error) {
    statusDiv.innerText = "Error: " + error.message;
    statusDiv.style.color = "red";
  } finally {
    submitBtn.disabled = false;
  }
}

// 3. VERIFY / GET ALL IDENTITIES
async function verifyIdentity() {
  const address = document.getElementById('verifyAddress').value;
  const resultDiv = document.getElementById('verifyResult');
  
  if (!address) { alert("Enter an address first"); return; }
  
  resultDiv.innerHTML = "Fetching identities...";
  
  try {
    const res = await fetch(`${API_URL}/identity/${address}`);
    const data = await res.json();
    
    if (res.ok) {
      // Loop through all identities returned
      let html = `<p style="color:green"><strong>Found ${data.count} Identities:</strong></p>`;
      
      data.identities.forEach(id => {
        html += `
        <div style="background:#e3f2fd; padding:10px; border-radius:5px; margin-top:10px; border-left: 4px solid #2196F3;">
          <div style="font-size:0.8rem; color:#666; font-weight:bold;">ID #${id.index}</div>
          <p><strong>Name:</strong> ${id.name}</p>
          <p><strong>Email:</strong> ${id.email}</p>
          <p><strong>Metadata:</strong> ${id.metadata}</p>
        </div>`;
      });
      
      resultDiv.innerHTML = html;
    } else {
      resultDiv.innerHTML = `<p style="color:red;">${data.error}</p>`;
    }
  } catch (err) {
    resultDiv.innerHTML = `<p style="color:red;">Connection Error</p>`;
  }
}

async function decodeQR() {
  const fileInput = document.getElementById('qrInput');
  const decodeResult = document.getElementById('decodeResult');
  
  if (!fileInput.files.length) { alert("Select a QR image first"); return; }
  
  const formData = new FormData();
  formData.append('file', fileInput.files[0]);
  
  decodeResult.innerText = "Decoding...";
  
  try {
    const res = await fetch(`${API_URL}/decode_qr`, { method: 'POST', body: formData });
    const data = await res.json();
    if (res.ok) {
      decodeResult.innerHTML = `<strong>Hash:</strong> <span style="background:#eee; padding:2px;">${data.qr_data}</span>`;
    } else {
      decodeResult.innerText = "Error: " + data.error;
    }
  } catch (err) {
    decodeResult.innerText = "Error: " + err.message;
  }
}

function openModal(txHash, dataHash, qrSrc) {
  const modal = document.getElementById("qrModal");
  const modalBody = document.getElementById("modalBody");
  
  let imgHtml = qrSrc ? `<img src="${qrSrc}" alt="QR Code" style="width: 200px; border: 1px solid #ddd; border-radius:8px; margin-bottom:15px;">` : '';
  
  modalBody.innerHTML = `
    <h2 style="text-align:center; margin-top:0; color:#333;"><i class="fas fa-id-card"></i> Identity Processed</h2>
    <div class="id-card-wrapper">
        <div class="verified-badge"><i class="fas fa-check-circle"></i> ON-CHAIN</div>
        ${imgHtml}
        <div style="width:100%;">
            <div class="hash-label">Transaction Hash</div>
            <div class="hash-value">${txHash}</div>
        </div>
        <button onclick="closeModal()" style="margin-top:20px; background:#666;">Close Window</button>
    </div>
  `;
  modal.style.display = "block";
}

function closeModal() { document.getElementById("qrModal").style.display = "none"; }
window.onclick = function(event) { if (event.target == document.getElementById("qrModal")) closeModal(); }
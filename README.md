Digital Identity Wallet (Backend-Signed)

A blockchain-based Digital Identity system that allows users to create, store, and verify identities on an Ethereum-compatible blockchain (Ganache).

Key Architecture: Unlike typical DApps, this project does not require MetaMask on the frontend. The Python backend manages the private key and signs transactions on behalf of the user, making the user experience smoother for non-crypto natives.

🚀 Features

Create Identity: Mint a new digital identity (Name, Email, Metadata) to the blockchain.

Multiple Identities: Support for multiple identity profiles per wallet address.

Update Identity: Modify existing identity details on-chain.

QR Code Generation: Automatically generates a QR code containing the identity hash.

Verification: Fetch and verify identity details directly from the blockchain using a wallet address.

QR Decoding: Upload a QR code image to reveal the hidden data hash.

Health Check: Real-time status indicator for Backend <-> Ganache connection.

🛠️ Tech Stack 

Frontend: HTML5, CSS3, JavaScript (Vanilla), FontAwesome.

Backend: Python (Flask).

Blockchain Interaction: Web3.py (v6+).

Smart Contract: Solidity (v0.8.0).

Local Blockchain: Ganache.

Utilities: qrcode, Pillow, pyzbar (for QR handling).

⚙️ Installation & Setup

1. Prerequisites

Python 3.x

Ganache (Quickstart workspace on port 7545)

Remix IDE (For deploying the contract)

2. Clone/Setup Project

Ensure your project folder has the following structure:

/backend
  ├── app.py                  # Main Flask Server
  ├── crypto.py               # Hashing logic
  ├── qr.py                   # QR Code generation/decoding
  ├── DigitalIdentityWallet.sol    # Smart Contract Code
  ├── DigitalIdentityWallet_abi.json # Contract ABI
  ├── index.html              # Frontend UI
  ├── styles.css              # Styles
  └── app.js                  # Frontend Logic


3. Install Dependencies

Run the following command in your terminal:

pip install flask flask-cors web3 qrcode pillow pyzbar


Note: On Linux, you may need sudo apt-get install libzbar0 for QR decoding.

4. Deploy Smart Contract

Open Ganache and ensure it is running on HTTP://127.0.0.1:7545.

Go to Remix IDE.

Create a file DigitalIdentityWallet.sol and paste the contract code.

Compile the contract.

Under "Deploy & Run", select Dev - Ganache Provider (connect to port 7545).

Click Deploy.

Copy the Deployed Contract Address.

5. Configure app.py

Open app.py and update the following variables:

# Line ~26: Replace with your deployed contract address
contract_address_raw = "0xYOUR_COPIED_ADDRESS_FROM_REMIX"

# Line ~36: Replace with a Private Key from one of your Ganache accounts
key = "PASTE_YOUR_GANACHE_PRIVATE_KEY_HERE"


▶️ Running the Application

Start the Backend:

python app.py


Ensure you see "Running on https://www.google.com/search?q=http://127.0.0.1:5000"

Start the Frontend:

Simply open index.html in your browser.

Or for better performance: Serve it via Python:

python -m http.server 8000


Then visit http://localhost:8000.

📖 Usage Guide

Creating an Identity

Enter Name, Email, and Metadata (JSON format recommended).

Click Create.

Wait for the "Success" modal. It will show your Transaction Hash and a QR Code.

Verifying an Identity

Copy your Wallet Address (the one associated with the Private Key in app.py).

Paste it into the "Check Identity" box.

Click Fetch.

You will see a list of all identities created by that wallet.

Decoding a QR Code

Save the QR code image generated during creation.

In the "Verify QR Image" section, upload the file.

Click Decode to see the raw hash hidden inside.


📜 License

MIT License. Created for educational purposes.
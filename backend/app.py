from flask import Flask, request, jsonify, send_from_directory
from web3 import Web3
from flask_cors import CORS
import json
import os
import re
from crypto import hash_data
from qr import generate_qr_code, decode_qr_code

app = Flask(__name__)
CORS(app)

# 1. Connect to Blockchain
ganache_url = "http://127.0.0.1:7545"
web3 = Web3(Web3.HTTPProvider(ganache_url))

# 2. Load ABI
try:
    with open('DigitalIdentityWallet_abi.json', 'r') as abi_file:
        contract_abi = json.load(abi_file)
except FileNotFoundError:
    print("Error: ABI file not found.")
    exit(1)

# !!! TODO: REPLACE WITH NEW DEPLOYED ADDRESS !!!
contract_address_raw = "0x3B62aF1de48154182724aF6AE9805fc369bC3190"

try:
    contract_address = web3.to_checksum_address(contract_address_raw)
    contract = web3.eth.contract(address=contract_address, abi=contract_abi)
except Exception as e:
    print(f"Address Error: {e}")

def get_private_key():
    # !!! TODO: PASTE PRIVATE KEY HERE !!!
    key = "0xc1efbe9a7ca4e34c91052a433251ebc85168904379eaacf0285f5367433fd749"
    if "PASTE_YOUR" in key: return None
    return key

def validate_input(name, email):
    if not name or len(name) < 2: return "Name invalid."
    if not re.match(r"[^@]+@[^@]+\.[^@]+", email): return "Email invalid."
    return None

# --- ROUTES ---

@app.route('/health', methods=['GET'])
def health_check():
    if web3.is_connected():
        return jsonify({"status": "online", "blockNumber": web3.eth.block_number}), 200
    else:
        return jsonify({"status": "offline"}), 503

@app.route('/identity', methods=['POST'])
def create_identity():
    data = request.json
    name = data.get('name')
    email = data.get('email')
    metadata = data.get('metadata', '')

    error = validate_input(name, email)
    if error: return jsonify({"error": error}), 400

    try:
        data_hash = hash_data(json.dumps({'name': name, 'email': email, 'metadata': metadata}))
        qr_path = generate_qr_code(data_hash)

        private_key = get_private_key()
        if not private_key: return jsonify({"error": "No Private Key"}), 500

        account = web3.eth.account.from_key(private_key)
        
        # Call createIdentity (It now Pushes to array)
        tx = contract.functions.createIdentity(name, email, metadata).build_transaction({
            'from': account.address,
            'nonce': web3.eth.get_transaction_count(account.address),
            'gas': 3000000,
            'gasPrice': web3.to_wei('20', 'gwei')
        })

        signed_tx = web3.eth.account.sign_transaction(tx, private_key=private_key)
        tx_hash = web3.eth.send_raw_transaction(signed_tx.raw_transaction)
        web3.eth.wait_for_transaction_receipt(tx_hash)

        return jsonify({
            "message": "Identity Added to Wallet",
            "transactionHash": tx_hash.hex(),
            "dataHash": data_hash,
            "qrCodePath": qr_path
        }), 201

    except Exception as e:
        return jsonify({"error": str(e)}), 400

@app.route('/identity/<address>', methods=['GET'])
def get_identities(address):
    try:
        address = web3.to_checksum_address(address)
        
        # Check count
        count = contract.functions.getIdentityCount(address).call()
        if count == 0:
            return jsonify({"error": "No identities found", "identities": []}), 404

        # Get All Identities
        raw_identities = contract.functions.getAllIdentities(address).call()
        
        # Format the data (Web3 returns tuples)
        formatted_identities = []
        for i, ident in enumerate(raw_identities):
            # ident structure: (name, email, metadata, exists)
            formatted_identities.append({
                "index": i,
                "name": ident[0],
                "email": ident[1],
                "metadata": ident[2]
            })

        return jsonify({"identities": formatted_identities, "count": count}), 200
    except Exception as e:
        print(e)
        return jsonify({"error": str(e)}), 400

@app.route('/update_identity', methods=['POST'])
def update_identity():
    data = request.json
    index = int(data.get('index', 0)) # Default to 0 if not sent
    name = data.get('name')
    email = data.get('email')
    metadata = data.get('metadata', '')

    try:
        private_key = get_private_key()
        account = web3.eth.account.from_key(private_key)

        tx = contract.functions.updateIdentity(index, name, email, metadata).build_transaction({
            'from': account.address,
            'nonce': web3.eth.get_transaction_count(account.address),
            'gas': 3000000,
            'gasPrice': web3.to_wei('20', 'gwei')
        })

        signed_tx = web3.eth.account.sign_transaction(tx, private_key=private_key)
        tx_hash = web3.eth.send_raw_transaction(signed_tx.raw_transaction)
        web3.eth.wait_for_transaction_receipt(tx_hash)

        return jsonify({"message": "Identity Updated", "transactionHash": tx_hash.hex()}), 200
    except Exception as e:
        return jsonify({"error": str(e)}), 400

@app.route('/decode_qr', methods=['POST'])
def decode_qr():
    if 'file' not in request.files: return jsonify({"error": "No file"}), 400
    try:
        decoded = decode_qr_code(request.files['file'])
        if not decoded: return jsonify({"error": "Fail decode"}), 400
        return jsonify({"qr_data": decoded}), 200
    except Exception as e: return jsonify({"error": str(e)}), 500

@app.route('/qr/<path:filename>')
def serve_qr(filename): return send_from_directory('.', filename)

if __name__ == '__main__':
    app.run(debug=True, port=5000)
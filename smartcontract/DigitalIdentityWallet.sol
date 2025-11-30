// SPDX-License-Identifier: MIT
pragma solidity ^0.8.0;

contract DigitalIdentityWallet {
    struct Identity {
        string name;
        string email;
        string metadata;
        bool exists;
    }

    // CHANGED: Mapping now points to an Array [] of Identities
    mapping(address => Identity[]) private identities;

    event IdentityCreated(address indexed user, uint256 index, string name);
    event IdentityUpdated(address indexed user, uint256 index, string name);

    // 1. Create (Push to Array)
    function createIdentity(string memory name, string memory email, string memory metadata) public {
        identities[msg.sender].push(Identity(name, email, metadata, true));
        uint256 index = identities[msg.sender].length - 1;
        emit IdentityCreated(msg.sender, index, name);
    }

    // 2. Update (Specify Index)
    function updateIdentity(uint256 index, string memory name, string memory email, string memory metadata) public {
        require(index < identities[msg.sender].length, "Identity index does not exist");
        identities[msg.sender][index] = Identity(name, email, metadata, true);
        emit IdentityUpdated(msg.sender, index, name);
    }

    // 3. Get All Identities for a User
    function getAllIdentities(address user) public view returns (Identity[] memory) {
        return identities[user];
    }

    // 4. Get Total Count
    function getIdentityCount(address user) public view returns (uint256) {
        return identities[user].length;
    }
}
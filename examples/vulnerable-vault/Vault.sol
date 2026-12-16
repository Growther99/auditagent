// SPDX-License-Identifier: MIT
// DEMO TARGET ONLY — intentionally vulnerable sample written for the
// AuditAgent OSS demo. Do not deploy. Not copied from any real project.
pragma solidity ^0.8.20;

contract DemoVault {
    address public owner;
    mapping(address => uint256) public balances;

    constructor() {
        owner = msg.sender;
    }

    function deposit() external payable {
        balances[msg.sender] += msg.value;
    }

    // BUG (demo): ETH is sent before the balance is zeroed -> reentrancy.
    function withdraw() external {
        uint256 amount = balances[msg.sender];
        require(amount > 0, "nothing to withdraw");
        (bool ok, ) = msg.sender.call{value: amount}("");
        require(ok, "transfer failed");
        balances[msg.sender] = 0;
    }

    // BUG (demo): tx.origin authorization -> phishing via intermediary.
    function sweep() external {
        require(tx.origin == owner, "not owner");
        payable(owner).transfer(address(this).balance);
    }

    // BUG (demo): unchecked low-level call return value.
    function payout(address to, uint256 amount) external {
        require(msg.sender == owner, "not owner");
        to.call{value: amount}("");
    }
}

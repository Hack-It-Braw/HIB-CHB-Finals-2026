// SPDX-License-Identifier: MIT
pragma solidity ^0.8.20;

contract Roulette {
    uint256 public spinCount;
    bytes32 private secretFlag;

    constructor(bytes32 _secretFlag) {
        secretFlag = _secretFlag;
    }

    function spin(uint256 guess) external returns (bool) {
        spinCount++;
        return guess == uint256(secretFlag);
    }
}

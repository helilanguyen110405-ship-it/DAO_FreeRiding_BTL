
// SPDX-License-Identifier: MIT
pragma solidity ^0.8.28;

contract PublicGoodsDAO {
    address public admin;

    uint256 public currentEpoch;
    uint256 public epochDuration;
    uint256 public epochStartTime;

    uint256 public treasury;
    uint256 public memberCount;

    mapping(address => bool) public isMember;

    // So tien moi thanh vien dong gop trong tung ky
    mapping(uint256 => mapping(address => uint256))
        public contributions;

    // Trang thai dong cua tung ky
    mapping(uint256 => bool) public epochClosed;

    event MemberRegistered(address indexed member);

    event ContributionMade(
        address indexed member,
        uint256 indexed epoch,
        uint256 amount
    );

    event EpochClosed(uint256 indexed epoch);

    event NewEpochStarted(uint256 indexed epoch);

    event PublicGoodFunded(
        address indexed recipient,
        uint256 amount
    );

    modifier onlyAdmin() {
        require(msg.sender == admin, "Only admin");
        _;
    }

    modifier onlyMember() {
        require(isMember[msg.sender], "Not a DAO member");
        _;
    }

    constructor(uint256 _epochDuration) {
        require(_epochDuration > 0, "Invalid duration");

        admin = msg.sender;
        epochDuration = _epochDuration;

        currentEpoch = 1;
        epochStartTime = block.timestamp;
    }

    // Dang ky thanh vien DAO
    function registerMember() external {
        require(!isMember[msg.sender], "Already registered");

        isMember[msg.sender] = true;
        memberCount++;

        emit MemberRegistered(msg.sender);
    }

    // Dong gop ETH vao quy chung
    function contribute() external payable onlyMember {
        require(msg.value > 0, "Contribution must be positive");
        require(!epochClosed[currentEpoch], "Epoch is closed");

        contributions[currentEpoch][msg.sender] += msg.value;
        treasury += msg.value;

        emit ContributionMade(
            msg.sender,
            currentEpoch,
            msg.value
        );
    }

    // Ket thuc ky dong gop
    function closeEpoch() external onlyAdmin {
        require(!epochClosed[currentEpoch], "Already closed");

        require(
            block.timestamp >= epochStartTime + epochDuration,
            "Epoch not finished"
        );

        epochClosed[currentEpoch] = true;

        emit EpochClosed(currentEpoch);
    }

    // Bat dau ky tiep theo
    function startNextEpoch() external onlyAdmin {
        require(epochClosed[currentEpoch], "Current epoch not closed");

        currentEpoch++;
        epochStartTime = block.timestamp;

        emit NewEpochStarted(currentEpoch);
    }

    // Kiem tra mot thanh vien co an theo hay khong
    function isFreeRider(
        uint256 _epoch,
        address _member
    ) external view returns (bool) {
        require(isMember[_member], "Not a DAO member");
        require(epochClosed[_epoch], "Epoch not closed");

        return contributions[_epoch][_member] == 0;
    }

    // Tai tro hang hoa cong tu quy DAO
    function fundPublicGood(
        address payable recipient,
        uint256 amount
    ) external onlyAdmin {
        require(recipient != address(0), "Invalid recipient");
        require(amount > 0, "Amount must be positive");
        require(amount <= treasury, "Insufficient treasury");

        treasury -= amount;

        (bool success, ) = recipient.call{value: amount}("");
        require(success, "Transfer failed");

        emit PublicGoodFunded(recipient, amount);
    }

    // Lay so tien dong gop cua mot thanh vien
    function getContribution(
        uint256 _epoch,
        address _member
    ) external view returns (uint256) {
        return contributions[_epoch][_member];
    }
}

const { expect } = require("chai");
const { ethers } = require("hardhat");
const { time } = require("@nomicfoundation/hardhat-network-helpers");

describe("PublicGoodsDAO", function () {
  const EPOCH_DURATION = 3600;

  async function deployDAO() {
    const [admin, alice, bob, recipient] = await ethers.getSigners();

    const DAO = await ethers.getContractFactory("PublicGoodsDAO");
    const dao = await DAO.deploy(EPOCH_DURATION);

    await dao.waitForDeployment();

    return { dao, admin, alice, bob, recipient };
  }

  // Test 1: Kiem tra trien khai contract
  it("1. Should initialize DAO correctly", async function () {
    const { dao, admin } = await deployDAO();

    expect(await dao.admin()).to.equal(admin.address);
    expect(await dao.currentEpoch()).to.equal(1);
    expect(await dao.epochDuration()).to.equal(EPOCH_DURATION);
    expect(await dao.treasury()).to.equal(0);
    expect(await dao.memberCount()).to.equal(0);
  });

  // Test 2: Dang ky thanh vien
  it("2. Should allow users to register", async function () {
    const { dao, alice } = await deployDAO();

    await expect(dao.connect(alice).registerMember())
      .to.emit(dao, "MemberRegistered")
      .withArgs(alice.address);

    expect(await dao.isMember(alice.address)).to.equal(true);
    expect(await dao.memberCount()).to.equal(1);
  });

  // Test 3: Khong cho dang ky trung
  it("3. Should prevent duplicate registration", async function () {
    const { dao, alice } = await deployDAO();

    await dao.connect(alice).registerMember();

    await expect(dao.connect(alice).registerMember()).to.be.revertedWith(
      "Already registered",
    );
  });

  // Test 4: Nguoi khong phai thanh vien khong duoc dong gop
  it("4. Should reject contributions from non-members", async function () {
    const { dao, alice } = await deployDAO();

    await expect(
      dao.connect(alice).contribute({
        value: ethers.parseEther("1"),
      }),
    ).to.be.revertedWith("Not a DAO member");
  });

  // Test 5: Ghi nhan dong gop va cap nhat quy
  it("5. Should record contributions and update treasury", async function () {
    const { dao, alice } = await deployDAO();

    await dao.connect(alice).registerMember();

    const amount = ethers.parseEther("1");

    await expect(dao.connect(alice).contribute({ value: amount }))
      .to.emit(dao, "ContributionMade")
      .withArgs(alice.address, 1, amount);

    expect(await dao.getContribution(1, alice.address)).to.equal(amount);

    expect(await dao.treasury()).to.equal(amount);
  });

  // Test 6: Khong cho dong gop so tien bang 0
  it("6. Should reject zero contributions", async function () {
    const { dao, alice } = await deployDAO();

    await dao.connect(alice).registerMember();

    await expect(
      dao.connect(alice).contribute({ value: 0 }),
    ).to.be.revertedWith("Contribution must be positive");
  });

  // Test 7: Khong cho ket thuc ky qua som
  it("7. Should prevent closing an unfinished epoch", async function () {
    const { dao, admin } = await deployDAO();

    await expect(dao.connect(admin).closeEpoch()).to.be.revertedWith(
      "Epoch not finished",
    );
  });

  // Test 8: Phat hien thanh vien an theo
  it("8. Should identify free-riders after epoch closes", async function () {
    const { dao, admin, alice, bob } = await deployDAO();

    await dao.connect(alice).registerMember();
    await dao.connect(bob).registerMember();

    await dao.connect(alice).contribute({
      value: ethers.parseEther("1"),
    });

    await time.increase(EPOCH_DURATION + 1);

    await dao.connect(admin).closeEpoch();

    expect(await dao.isFreeRider(1, alice.address)).to.equal(false);

    expect(await dao.isFreeRider(1, bob.address)).to.equal(true);
  });

  // Test 9: Bat dau ky dong gop tiep theo
  it("9. Should start the next epoch after closing current epoch", async function () {
    const { dao, admin } = await deployDAO();

    await time.increase(EPOCH_DURATION + 1);

    await dao.connect(admin).closeEpoch();
    await dao.connect(admin).startNextEpoch();

    expect(await dao.currentEpoch()).to.equal(2);
  });

  // Test 10: Su dung quy de tai tro hang hoa cong
  it("10. Should fund a public good from the treasury", async function () {
    const { dao, alice, recipient } = await deployDAO();

    await dao.connect(alice).registerMember();

    const contribution = ethers.parseEther("2");
    const funding = ethers.parseEther("1");

    await dao.connect(alice).contribute({
      value: contribution,
    });

    const balanceBefore = await ethers.provider.getBalance(recipient.address);

    await expect(dao.fundPublicGood(recipient.address, funding))
      .to.emit(dao, "PublicGoodFunded")
      .withArgs(recipient.address, funding);

    const balanceAfter = await ethers.provider.getBalance(recipient.address);

    expect(balanceAfter - balanceBefore).to.equal(funding);
    expect(await dao.treasury()).to.equal(ethers.parseEther("1"));
  });
});

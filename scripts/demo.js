const { ethers } = require("hardhat");
const fs = require("fs");
const path = require("path");

async function main() {
  // Doc dia chi contract da deploy
  const deploymentPath = path.join(
    __dirname,
    "..",
    "deployments",
    "local.json",
  );

  if (!fs.existsSync(deploymentPath)) {
    throw new Error("Chua co file deployment. Hay deploy contract truoc.");
  }

  const deployment = JSON.parse(fs.readFileSync(deploymentPath, "utf8"));

  const contractAddress = deployment.contractAddress;

  // Lay cac tai khoan thu nghiem
  const [admin, alice, bob, carol] = await ethers.getSigners();

  const DAO = await ethers.getContractFactory("PublicGoodsDAO");
  const dao = DAO.attach(contractAddress);

  console.log("\n========== DAO DEMO ==========");
  console.log("Contract:", contractAddress);

  // 1. Dang ky thanh vien
  console.log("\n1. REGISTER MEMBERS");

  await (await dao.connect(alice).registerMember()).wait();
  await (await dao.connect(bob).registerMember()).wait();
  await (await dao.connect(carol).registerMember()).wait();

  console.log("Alice registered:", alice.address);
  console.log("Bob registered:", bob.address);
  console.log("Carol registered:", carol.address);

  console.log("Total members:", (await dao.memberCount()).toString());

  // 2. Dong gop
  console.log("\n2. MAKE CONTRIBUTIONS");

  await (
    await dao.connect(alice).contribute({
      value: ethers.parseEther("1"),
    })
  ).wait();

  await (
    await dao.connect(bob).contribute({
      value: ethers.parseEther("0.5"),
    })
  ).wait();

  // Carol khong dong gop

  console.log("Alice contributed: 1 ETH");
  console.log("Bob contributed: 0.5 ETH");
  console.log("Carol contributed: 0 ETH");

  console.log("Treasury:", ethers.formatEther(await dao.treasury()), "ETH");

  // 3. Cho het thoi gian ky
  console.log("\n3. WAIT FOR EPOCH TO FINISH");

  await ethers.provider.send("evm_increaseTime", [61]);
  await ethers.provider.send("evm_mine", []);

  // 4. Admin dong ky
  console.log("\n4. CLOSE EPOCH");

  await (await dao.connect(admin).closeEpoch()).wait();

  console.log("Epoch 1 closed.");

  // 5. Kiem tra free-rider
  console.log("\n5. FREE-RIDER DETECTION");

  const aliceStatus = await dao.isFreeRider(1, alice.address);
  const bobStatus = await dao.isFreeRider(1, bob.address);
  const carolStatus = await dao.isFreeRider(1, carol.address);

  console.log("Alice is free-rider:", aliceStatus);
  console.log("Bob is free-rider:", bobStatus);
  console.log("Carol is free-rider:", carolStatus);

  // 6. Tong ket
  console.log("\n6. FINAL RESULT");

  console.log(
    "Total treasury:",
    ethers.formatEther(await dao.treasury()),
    "ETH",
  );

  console.log("DAO members:", (await dao.memberCount()).toString());

  console.log("========== END DEMO ==========\n");
}

main().catch((error) => {
  console.error(error);
  process.exitCode = 1;
});

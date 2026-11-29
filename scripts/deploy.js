const { ethers } = require("hardhat");
const fs = require("fs");
const path = require("path");

async function main() {
  const [admin] = await ethers.getSigners();

  console.log("Deploying DAO...");
  console.log("Admin:", admin.address);

  // Thoi gian moi ky: 60 giay
  const epochDuration = 60;

  const DAO = await ethers.getContractFactory("PublicGoodsDAO");
  const dao = await DAO.deploy(epochDuration);

  await dao.waitForDeployment();

  const address = await dao.getAddress();

  console.log("PublicGoodsDAO deployed at:", address);
  console.log("Current epoch:", (await dao.currentEpoch()).toString());
  console.log("Epoch duration:", epochDuration, "seconds");

  // Luu dia chi contract de script demo su dung
  const deploymentFolder = path.join(__dirname, "..", "deployments");

  if (!fs.existsSync(deploymentFolder)) {
    fs.mkdirSync(deploymentFolder, { recursive: true });
  }

  fs.writeFileSync(
    path.join(deploymentFolder, "local.json"),
    JSON.stringify(
      {
        contractAddress: address,
        network: "localhost",
        epochDuration: epochDuration,
      },
      null,
      2,
    ),
  );

  console.log("Deployment information saved.");
}

main().catch((error) => {
  console.error(error);
  process.exitCode = 1;
});

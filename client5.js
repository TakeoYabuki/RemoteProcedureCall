const net = require("net");

const request = {
  "method": "sort",
  "params": [["Mint", "Yuki", "Moca", "George", "Carl","Koume", "Anzu"]],
  "param_types": "string[]",
  "id": 5
};

const client = net.createConnection("/tmp/stream_rpc_socket", () => {
  console.log("connected to server");
  client.write(JSON.stringify(request) + "\n");
});

client.on("data", (data) => {
  console.log("server says:", data.toString());
});

client.on("end", () => {
  console.log("server disconnected");
});

// エラー発生時の処理
client.on("error", (err) => {
  console.error("Connection error:", err.message);
});

const net = require("net");

const request = {
  "method": "floor",
  "params": 9.65,
  "param_types": "double",
  "id": 1
};

const client = net.createConnection("/tmp/stream_rpc_socket", () => {
  console.log("connected to server");
  //リクエストをJSON形式の文字列に変換
  client.write(JSON.stringify(request) + "\n");
});

//サーバーからデータ受信
client.on("data", (data) => {
  console.log("server says:", data.toString());
});
//サーバーが送信側の接続を終了
client.on("end", () => {
  console.log("server disconnected");
});

// エラー発生時の処理
client.on("error", (err) => {
  console.error("Connection error:", err.message);
});
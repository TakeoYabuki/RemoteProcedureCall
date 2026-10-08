# UNIXドメインソケットを使用したRPCシステム

## 概要

Pythonで実装したRPC（Remote Procedure Call）サーバと、Node.jsで実装したクライアントを使用して、UNIXドメインソケットによるプロセス間通信を行うプログラムです。

クライアントからJSON形式のリクエストを送信し、サーバ側で指定されたメソッドを実行します。実行結果はJSON形式でクライアントへ返されます。

## 使用技術

- Python 3
- Node.js
- UNIXドメインソケット（AF_UNIX / SOCK_STREAM）
- JSON

Pythonでは `socket`、`os`、`json`、`math` を使用しています。

Node.jsでは標準モジュールの `net` を使用しています。

## ファイル構成

```text
project/
├── server.py
├── client1.js
├── client2.js
├── client3.js
├── client4.js
├── client5.js
└── README.md
```

| ファイル | 実行するメソッド |
|---|---|
| client1.js | floor |
| client2.js | nroot |
| client3.js | reverse |
| client4.js | validAnagram |
| client5.js | sort |

## 実装したメソッド

### 1. floor

数値の小数部分を切り捨て、整数を返します。

例：`floor(9.65)` → `9`

### 2. nroot

指定された数値のn乗根を求めます。

例：`nroot(3, 81)` → `4.3267487109222245`

### 3. reverse

文字列を逆順にして返します。

例：`reverse("Yes! We can!")` → `"!naC eW !seY"`

### 4. validAnagram

2つの文字列がアナグラムの関係にあるかを判定します。

例：`validAnagram("yukimocamint", "mocayukimint")` → `true`

### 5. sort

文字列の配列をアルファベット順に並び替えます。

例：

`["Mint", "Yuki", "Moca", "Goerge", "Carl", "Koume", "Anzu"]`

結果：

`["Anzu", "Carl", "Goerge", "Koume", "Mint", "Moca", "Yuki"]`

## 実行方法

### 1. Pythonサーバを起動

```bash
python3 server.py
```

サーバは以下のソケットパスで接続を待ち受けます。

```text
/tmp/stream_rpc_socket
```

### 2. Node.jsクライアントを実行

別のターミナルを開き、実行したいメソッドに対応するクライアントを起動します。

```bash
node client1.js
node client2.js
node client3.js
node client4.js
node client5.js
```

各クライアントは独立して実行できます。

### 3. サーバの停止

サーバを実行しているターミナルで `Ctrl + C` を押します。

サーバ終了時にはソケットファイルを削除します。

## 通信仕様

### リクエスト形式

クライアントはJSON形式で次の情報を送信します。

```json
{
  "method": "floor",
  "params": 9.65,
  "param_types": "double",
  "id": 1
}
```

| フィールド | 説明 |
|---|---|
| method | 実行するメソッド名 |
| params | メソッドに渡す引数 |
| param_types | 引数の型 |
| id | リクエスト識別子 |

### 正常レスポンス

```json
{
  "results": 9,
  "result_type": "int",
  "id": 1
}
```

### エラーレスポンス

```json
{
  "error": "unknown method 'unknown'",
  "id": 101
}
```

JSONデータの末尾には改行文字（`\n`）を付け、メッセージの終端を識別しています。

## サーバ側の処理

1. UNIXドメインソケットを作成して接続を待機する。
2. クライアントからJSONリクエストを受信する。
3. JSONを解析してメソッド名・引数・型情報・IDを取得する。
4. 指定されたメソッドが存在するか確認する。
5. 引数の数と型を検証する。
6. 対応するメソッドを実行する。
7. 実行結果またはエラーをJSON形式で返す。
8. クライアントとの接続を終了し、次の接続を待機する。

## エラー処理

以下のような不正なリクエストに対応しています。

- 存在しないメソッド
- 引数の不足・過剰
- 引数の型の不一致
- `param_types` の不足・不正な形式
- 配列内の要素の型不一致
- 0乗根などの不正な計算
- 必須フィールドの不足
- 不正なJSON形式
- リクエストサイズの超過

## 動作確認

### 正常系テスト

以下の5つのメソッドについて正常なレスポンスを確認しました。

- floor
- nroot
- reverse
- validAnagram
- sort

**結果：5件成功**

### 異常系テスト

存在しないメソッド、引数不足、型不一致、不正な型情報など、13種類の異常系テストを実施しました。

**結果：13件成功**

合計：18件のテストを実施し、すべて期待どおりの結果を確認しました。

## 学習内容

本課題を通して、以下の技術について学習しました。

- UNIXドメインソケットによるプロセス間通信
- PythonとNode.js間でのデータ送受信
- JSONのシリアライズ・デシリアライズ
- RPCの基本的な仕組み
- メソッドの動的呼び出し
- 引数の型・個数の検証
- 例外処理とエラーレスポンス
- ストリーム通信におけるメッセージ境界の扱い
import socket
import os
import json
import math

#---------------------
# 関数定義
#---------------------
def floor(x):
    return math.floor(x)

def nroot(n, x):
    if n == 0:
        raise ValueError("n must not be zero")

    if x < 0:
        if n % 2 == 0:
            raise ValueError("Even root of a negative number is not real")

        return -((-x) ** (1 / n))

    return x ** (1 / n)

def reverse(s):
    return s[::-1]

def anagram(x, y):
    return sorted(x) == sorted(y)

methods = {
    "floor": floor,
    "nroot": nroot,
    "reverse": reverse,
    "validAnagram": anagram,
    "sort": sorted
}

#メソッドごとの引数を定義
method_param_counts = {
    "floor": 1,
    "nroot": 2,
    "reverse": 1,
    "validAnagram": 2,
    "sort": 1
}

#---------------------
# 型チェック関数
#---------------------
def check_type(param, expected_type):

    if expected_type in ("string[]", "str[]"):
        return isinstance(param, list) and all(isinstance(x, str) for x in param)

    if expected_type in ("str", "string"):
        return isinstance(param, str)
    #boolの整数判定を防ぐためtype(param)を使用
    if expected_type == "int":
        return type(param) is int
    #小数点以下が0の場合(3.0など)に整数として処理されるのを防ぐためtype(pram)を使用
    if expected_type in ("float", "double"):
        return type(param) is float
    
    return False

#---------------------
# サーバークラス
#---------------------
class RPCServer:
    def __init__(self, sock_path):
        self.sock_path = sock_path
        if os.path.exists(sock_path):
            os.remove(sock_path)
        self.sock = socket.socket(socket.AF_UNIX, socket.SOCK_STREAM)
        self.sock.bind(sock_path)
        self.sock.listen(5)
        print(f"(starting up on {sock_path})")

#---------------------
# メインループ
#---------------------
    def run(self):
        try:
            while True:
                print("\nwaiting to receive message")
                #アドレス情報は使わないため第二引数を"_"に表記
                conn, _ = self.sock.accept()

                try:
                    self.handle_request(conn)
                finally:
                    conn.close()

        except KeyboardInterrupt:
            print("\nServer stopped by user")

        finally:
            print("closing server socket")
            self.sock.close()

            if os.path.exists(self.sock_path):
                os.unlink(self.sock_path)
    
    def handle_request(self, conn):
        request_id = None

        try:
            data = b""

            while b"\n" not in data:
                chunk = conn.recv(4096)

                if not chunk:
                    raise ValueError("Connection closed before complete request")

                data += chunk
                #受信データが1MBを超えた場合エラーにする(1024 * 1024 = 1,048,576バイト)
                if len(data) > 1024 * 1024:
                    raise ValueError("Request too large")

            json_data = data.split(b"\n", 1)[0]
            #json.loads() は、JSON形式の文字列をPythonのオブジェクトに変換する関数
            request = json.loads(json_data.decode("utf-8"))

            if not isinstance(request, dict):
                raise ValueError("Request must be a JSON object")

            request_id = request.get("id")

            print("received:", request)

            method, params, param_types, request_id = self.parse_request(request)

            # メソッドの存在確認
            if method not in methods:
                self.send_error(conn, f"unknown method '{method}'", request_id)
                return

            # メソッドごとの引数数チェック
            expected_count = method_param_counts[method]

            if len(params) != expected_count:
                self.send_error(conn, f"invalid param count: expected {expected_count}, got {len(params)}",request_id)
                return

            # 引数の型チェック
            if not self.validate_params(params, param_types, request_id, conn):
                return

            # メソッド実行（1回だけ）
            #paramsの*で引数の数を受け取った分展開する。
            results = methods[method](*params)
            self.send_response(conn, results, request_id)

        except Exception as e:
            print("Error handling request:", e)

            try:
                self.send_error(conn, str(e), request_id)
            except OSError as send_error_error:
                print("Failed to send error:", send_error_error)
#---------------------
# リクエスト受信
#---------------------
    def parse_request(self, request):
        method = request["method"]
        params = request["params"]
        if not isinstance(params, list):
            params = [params]
        param_types = request.get("param_types")
        request_id = request.get("id")
        return method, params, param_types, request_id

#---------------------
# 型チェック
#---------------------
    def validate_params(self, params, param_types, request_id, conn):
        if param_types is None:
            self.send_error(conn, "missing param_types", request_id)
            return False
        
        # param_type が list → 引数複数
        if isinstance(param_types, list):
            # パラメータ数不一致
            if len(param_types) != len(params):
                self.send_error(conn, f"param count mismatch: expected {len(param_types)}, got {len(params)}", request_id)
                return False
            # 型チェック本体
            for p, t in zip(params, param_types):
                if not check_type(p, t):
                    self.send_error(conn, f"invalid param type: expected {t}, got {p}", request_id)
                    return False
                
        # param_types が str → 引数1つ
        elif isinstance(param_types, str):
            if len(params) != 1:
                self.send_error(conn, f"invalid param count: expected 1. got {len(params)}", request_id)
                return False
            if not check_type(params[0], param_types):
                self.send_error(conn, f"invalid param type: expected {param_types}, got {params[0]}", request_id)
                return False
        else:
            self.send_error(conn, "invalid param_types format", request_id)
            return False
        return True

#---------------------
# レスポンス
#---------------------
    def send_response(self, conn, results, request_id):
        response = {
            "results": results,
            #resultsのデータ型を取得して文字列"int"として取得
            "result_type": type(results).__name__,
            "id": request_id
    }
        conn.sendall((json.dumps(response) + "\n").encode("utf-8"))
        print("send response:", response)

#---------------------
# エラーメッセージ
#---------------------
    def send_error(self, conn, message, request_id):
        error = {"error": message, "id": request_id}
        conn.sendall((json.dumps(error) + "\n").encode("utf-8")) 
        print("send error:", error)

#---------------------
# サーバー起動
#---------------------
if __name__ == "__main__":
    server = RPCServer("/tmp/stream_rpc_socket")
    server.run()
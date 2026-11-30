"""プロジェクト直下の .env ファイルを読み込み、環境変数として使えるようにする

外部ライブラリを使わず、次の書き方だけに対応したシンプルな読み込み処理:

    # コメント行
    KEY=VALUE
    KEY="VALUE"（前後の引用符は取り除く）

すでに同じ名前の環境変数が設定されている場合は、そちらを優先する（.env の値で上書きしない）。
"""
import os


def load_env_file(path):
    """path の .env ファイルを読み込んで os.environ に設定する。ファイルがなければ何もしない"""
    if not os.path.exists(path):
        return

    with open(path, encoding='utf-8') as f:
        for line in f:
            line = line.strip()
            if not line or line.startswith('#') or '=' not in line:
                continue  # 空行・コメント行・形式が違う行は読み飛ばす
            key, value = line.split('=', 1)  # 最初の「=」で分ける（値の中の「=」はそのまま残す）
            key = key.strip()
            value = value.strip()
            if len(value) >= 2 and value[0] == value[-1] and value[0] in ('"', "'"):
                value = value[1:-1]
            os.environ.setdefault(key, value)


# PC 自身からのアクセス（http://127.0.0.1:8000/ など）。いつも許可する
LOCAL_HOSTS = ['localhost', '127.0.0.1', '[::1]']


def allowed_hosts_from_env(value):
    """環境変数 DJANGO_ALLOWED_HOSTS の値から、Django の ALLOWED_HOSTS を作る

    - 空（設定なし）: [] を返す。DEBUG=True の開発環境では、Django が localhost などを自動で許可する
      （これまでと同じ動作）
    - 'カンマ区切りのアドレス'（例: '192.168.1.10'）: PC 自身のアドレスに、そのアドレスを加えて返す。
      ALLOWED_HOSTS を空でなくすると Django の自動許可がなくなるため、PC 自身のアドレスも明示的に入れる
    - '*'（すべて許可）は、意図しない公開を防ぐため使えないようにする
    """
    hosts = [host.strip() for host in (value or '').split(',') if host.strip()]
    if not hosts:
        return []
    if '*' in hosts:
        from django.core.exceptions import ImproperlyConfigured
        raise ImproperlyConfigured(
            'DJANGO_ALLOWED_HOSTS に「*」（すべて許可）は使えません。'
            'スマホから確認するときは、PC の IP アドレス（例: 192.168.1.10）だけを書いてください。'
        )
    return LOCAL_HOSTS + [host for host in hosts if host not in LOCAL_HOSTS]

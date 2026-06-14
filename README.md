# 公開APIデータ収集（サンプル）

郵便番号リストを入力として、公開APIから住所情報を取得し、CSV/Excelに出力するサンプルです。

スクレイピングではなくAPIを利用するため、Webページ構造の変化に比較的強く、データ収集案件で説明しやすい構成です。

## できること

- 入力CSVから郵便番号リストを読み込み
- 公開APIへリクエスト
- 都道府県、市区町村、町域、カナを取得
- API取得件数、失敗件数をレポート
- CSVとExcelに出力
- API接続失敗時はサンプル確認用フォールバックデータで処理継続

## 実行結果

```
APIデータ収集レポート
====================================
- 入力件数      : 5 件
- API取得       : 5 件
- フォールバック : 0 件
- 取得失敗      : 0 件
- 出力CSV       : postal_addresses.csv
- 出力Excel     : postal_addresses.xlsx
```

## ファイル構成

```
api-data-collection-sample/
├─ raw/postal_codes.csv
├─ collect_postal_api.py
├─ output/
│  ├─ postal_addresses.csv
│  ├─ postal_addresses.xlsx
│  └─ api_report.txt
├─ requirements.txt
└─ README.md
```

## 使い方

```bash
pip install -r requirements.txt
python collect_postal_api.py
```

## 技術メモ

- Python / requests / pandas / openpyxl
- APIリクエスト
- JSONレスポンス解析
- タイムアウト設定
- アクセス間隔の設定
- CSV/Excel出力
- フォールバック処理

---
*実案件ではAPIの利用規約、リクエスト上限、APIキーの扱い、取得項目、保存形式を確認してから対応します。*

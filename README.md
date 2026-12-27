# 你想食乜

香港持牌食肆搜尋＋社交平台公開帖熱度抽樣。繁體中文靜態網站，準備推上 GitHub Pages。
網站加咗 `noindex,nofollow` 同 robots.txt 禁止收錄，但 GitHub Pages 免費網站本身公開，有連結任何人睇到，唔係真私人。

## 數據來源

- 餐廳底庫：食物環境衞生署 data.gov.hk「食肆牌照」數據集，繁體中文 XML
  （https://www.fehd.gov.hk/tc_chi/licensing/license/text/LP_Restaurants_TC.XML），每日更新。
  欄位只有店名、地址、食環署分區、牌照類別、牌照編號、到期日、附加許可代碼。
  冇菜式、價錢、相、評分、營業時間——未查證嘅一律留空／標「未核實」，唔作資料。
  店名寫「沒有記錄」係食環署原記錄。
- 地區篩選用香港 18 區：食環署「油尖」同「旺角」合併做油尖旺區，原始分區保留喺數據同餐廳頁。
- 熱度：Threads／IG／FB 公開帖抽樣。**基於公開帖抽樣，唔係全量食評**，掃唔晒全個平台，會漏。
  只顯示近 7／30 日提及次數、樣本數、原帖連結，唔出好評比例。
  排序依次按近30日提及、近7日提及、已知互動量（likes+comments，只計查到嘅數）、最近帖日期；
  互動量未知顯示「未知」，唔當 0，排序時唔加分，排名可能低估嗰啲帖。
  廣告／自家宣傳帖睇得出就標明，睇唔出標未核實。
- 唔抄 OpenRice 或其他平台資料庫；唔繞過登入、私人帳戶、反爬蟲。
- repo 唔放任何私人資料、密碼、token。

## 檔案

- `index.html` — 單頁網站（熱推榜、搜尋篩選、餐廳詳情，全部喺訪客瀏覽器行）
- `data/restaurants.json` — 由食環署 XML 生成嘅底庫
- `data/heat.json` — 熱度抽樣結果（提及次數、樣本、原帖連結）
- `scripts/build_data.py` — 重新下載 XML 生成 restaurants.json
- `robots.txt` — 禁止搜尋引擎收錄

## 更新方法

底庫更新（每日）：

```sh
python3 scripts/build_data.py
```

或者用本機 XML 重現：

```sh
python3 scripts/build_data.py --xml 路徑/LP_Restaurants_TC.XML
```

熱度更新：每日掃一次 Threads／IG／FB 公開帖（關鍵字矩陣輪住掃，平台限流就停，唔密掃），
餐廳名同底庫配對，低信心標明、配唔到列未配對，唔亂配；結果寫入 `data/heat.json`，
更新 `updated_at`，再推送。訪客瀏覽唔食 token；掃描本身由 Muse 執行。

## 本機試行

```sh
cd site && python3 -m http.server 8000
# 開 http://localhost:8000
```

直接開 `file://` 會因瀏覽器限制載入唔到 JSON，要用 http server。

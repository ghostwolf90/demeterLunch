# 好好吃飯｜孩子午餐，晚餐靈感

本文件涵蓋每日學校午餐作業、網站發布、午餐消息與語系維護。公開網站：[好好吃飯](https://haohaofood.cc)。

目前預設由北到南依序處理臺北市、桃園市、臺中市，共 578 所已驗證學校（臺北 147 校、桃園 188 校、臺中 243 校）。來源為教育部校園食材登錄平臺的同日公開供餐紀錄。全臺縣市與行政區的共用順序保存在 `data/reference/taiwan-region-order.json`；縣市依地理順序處理，縣市內行政區依中華郵政三碼郵遞區號由小到大排列，共用同一郵遞區號時保留市內既有順序。苗栗、彰化與臺南的既有名冊及歷史資料保留，但不再加入公開選單或每日午餐抓取。

## 1. 日常使用：選一個入口即可

請在專案根目錄執行。以下兩行的結果相同，**擇一執行，不必先後各跑一次**：

```bash
# 建議使用：預設就會發布
python3 scripts/update_school_meals_by_district.py

# 多縣市入口：必須加 --publish 才會發布
python3 scripts/update_all_school_meals.py --publish
```

未指定日期時，使用**臺北時區當天**。兩個入口共用同一套逐區流程、進度檔與執行鎖。

> **不要用 `scripts/update_all_taichung_schools.py` 更新三市。** 這是保留舊操作方式的臺中入口；未指定 `--city` 時，程式會自動限制為 `臺中市`，**不會包含臺北或桃園**。要更新完整名冊，請使用上面的 `update_school_meals_by_district.py`，或執行 `update_all_school_meals.py --publish`。

| 使用方式 | 下載與驗證 | 每區完成後發布 | 結束後重建本機資料 |
| --- | --- | --- | --- |
| `update_school_meals_by_district.py` | 是 | 是 | 是 |
| `update_school_meals_by_district.py --no-publish` | 是 | 否 | 是 |
| `update_all_school_meals.py --publish` | 是 | 是 | 是 |
| `update_all_school_meals.py` | 是 | 否 | 是 |

本機重建會在所選範圍有有效資料時執行。這兩個入口都已整合下載、資料驗證與發布，日常操作不必另跑下載器、校讀器或獨立發布器。

## 2. 執行前準備

- Python 3.10 以上，下載與驗證使用標準函式庫，無須額外安裝 Python 套件。
- Node.js 22.13 以上，用於結束時的 JavaScript 語法檢查。
- macOS 或 Linux；目前執行鎖使用 `fcntl`，不支援直接在 Windows Python 執行。
- 保持網路連線，長時間收集時避免電腦休眠。
- 發布需要已設定的本機憑證 `.secrets/site_publish_token`。

預設會同時處理 2 所學校，但所有工作共用同一個全域節流器，官方 API 請求起始時間仍至少間隔 1.2 秒。若官方網站當日不穩定，可以用 `--workers 1` 降為單線；請勿縮短 `--interval` 來換取速度。

確認執行環境：

```bash
python3 --version
node --version
```

發布憑證由網站既有的發布設定提供，不是自行輸入任意字串即可使用。已設定者不必重新建立。憑證檔只能讓目前使用者讀取：

```bash
chmod 700 .secrets
chmod 600 .secrets/site_publish_token
```

憑證不得提交 Git、貼到訊息或放入公開檔案。缺少憑證、內容格式不符或權限過寬時，發布模式會在抓取前停止；只想先下載及驗證，可用 `--no-publish`。

## 3. 常用指令

### 更新指定日期並發布

```bash
python3 scripts/update_school_meals_by_district.py --date 2026-10-27
```

多縣市入口的等效寫法：

```bash
python3 scripts/update_all_school_meals.py --date 2026-10-27 --publish
```

以上兩種寫法都會由北到南依序處理臺北市、桃園市與臺中市。舊指令 `update_all_taichung_schools.py` 預設只處理臺中市，不能作為完整三市的等效寫法。

### 中斷、抓取失敗或發布失敗後接續

**重跑原本相同日期、相同食材模式的指令即可**，不必刪資料或加補抓參數：

```bash
python3 scripts/update_school_meals_by_district.py --date 2026-10-27
```

若是補昨天的資料，務必保留 `--date`；省略日期會改為處理今天。

### 只處理部分行政區

```bash
python3 scripts/update_school_meals_by_district.py \
  --date 2026-10-27 \
  --city 臺中市 \
  --district 西區 \
  --district 北區
```

`--city` 與 `--district` 都可重複使用。合併名冊有跨縣市同名行政區，因此指定 `--district` 時必須同時指定一個 `--city`。未指定城市時由北到南依序處理臺北、桃園、臺中；區域進度仍保存在相同日期的共用進度檔。

### 只下載與驗證，暫不發布

```bash
python3 scripts/update_school_meals_by_district.py --date 2026-10-27 --no-publish
```

之後移除 `--no-publish`，會沿用有效資料並補傳：

```bash
python3 scripts/update_school_meals_by_district.py --date 2026-10-27
```

### 官方修正菜單後，重新檢查已完成學校

一般續跑會跳過有效的已完成資料，**不會自動重新查詢這些學校是否有後續修正**。需要重新核對時使用 `--refresh-all`，也可搭配行政區縮小範圍：

```bash
python3 scripts/update_school_meals_by_district.py \
  --date 2026-10-27 \
  --district 西區 \
  --refresh-all
```

重新抓取後，內容雜湊相同的不重傳；內容有變則發布新資料，取代該校同日紀錄。

### 只收集菜色，不逐道查詢食材

```bash
python3 scripts/update_school_meals_by_district.py --date 2026-10-27 --skip-ingredients
```

省略 `--skip-ingredients` 才是完整食材模式。兩種模式分開保存進度；切換模式可能重新下載並再次發布該校同日資料，請依需求選定模式，避免反覆切換。

## 4. 每次執行的處理邏輯

1. **讀取名冊與進度**：預設讀取啟用學校名冊，按行政區分組；有指定區域時只處理該範圍。取得執行鎖，避免兩個入口同時操作。
2. **逐校下載或沿用資料**：有效的已完成候選資料可沿用；失敗、未公布、未檢查或檔案遺失的學校重新查詢。預設先查供餐狀態，有菜單才取得完整菜色與食材。
3. **驗證與保存**：核對所要求的學校、日期、來源、內容雜湊及資料結構。通過後保存 reviewed JSON；未驗證的候選資料不能直接發布。
4. **逐區發布**：一區處理完，就只上傳該區通過驗證、尚未發布或內容有變的學校。該區部分學校失敗，不阻擋其他成功學校，也不阻擋下一區。
5. **保存發布結果**：只有收到伺服器成功確認，才記錄該校已發布的內容雜湊；否則保留待發布狀態。
6. **輸出每區中文總結**，繼續下一區。
7. **更新本機資料**：全程處理結束後，若有有效資料，自動重建 SQLite、執行 `node --check web/app.js`，再重建 `dist/`。
8. **輸出全程中文總結**、待處理學校清單，以及官方資料抓取、Site 發布 API、本機建置的分段耗時。

這裡的「驗證」是每筆發布資料的來源與結構驗證，不是每區重跑整套開發測試。

### 成功的先上線，失敗的下次補

例如某區有 10 校，8 校取得有效菜單、1 校抓取失敗、1 校官方尚未公布：

- 先發布成功的 8 校，家長不用等其他區完成。
- 記錄另外 2 校的狀態，再處理下一區。
- 下次相同日期與模式重跑，補查這 2 校；已完成的 8 校沿用資料。
- 若 8 校資料抓好了但上傳失敗，下次直接補傳，不重新下載。

伺服器已收件但本機沒收到成功回應時，下一次可能重傳；後端以內容雜湊做冪等更新，避免重複建立同一校同一天的紀錄。冪等更新仍會使用上傳流量。

### 資料取代與保留規則

- `available`：有有效菜單，可驗證並發布。
- `no_meal`：官方明確表示不供餐，可驗證並發布。
- `not_published`：尚未公布完整資料，不等於不供餐，不發布空菜單。
- 下載或驗證失敗不刪除原本有效資料，也不能用別校或其他日期代替。
- 發布只新增或更新該批學校的同日紀錄，不清除其他學校或其他日期。
- 同日官方實際菜單優先於原本週菜單。公開餐盤與該日週瀏覽使用實際菜色，不混用舊菜色、舊食材用量或舊營養設計值；週菜單來源原檔留存備查，孩子既有食物相遇紀錄不改寫。

每日來源代表當下公開的實際供餐紀錄，不能預測下一餐或下週菜單。沒有偵測到過敏原不代表安全；嚴重過敏仍須向校方確認實際食材、製程與交叉接觸。

## 5. 中文總結怎麼看

每區結束會顯示類似內容：

```text
西區：本次發布成功 6 校。

【西區處理總結】
  學校總數：6 校
  有菜單：6 校
  官方不供餐：0 校
  尚未公布：0 校
  抓取／驗證失敗：0 校
  尚未檢查：0 校

  已發布：6 校
  有效資料待發布：0 校

  耗時：12.3 秒

```

全程結束會顯示：

```text
【本次全程總結】
  學校總數：578 校
  有菜單：578 校
  官方不供餐：0 校
  尚未公布：0 校
  抓取／驗證失敗：0 校
  尚未檢查：0 校

  已發布：578 校
  有效資料待發布：0 校

  耗時：78.4 秒

進度檔：…/data/monitor/district-updates/2026-10-27/with-ingredients.json
```

以上校數與秒數僅為範例。若只指定部分區域，全程總結也只統計所選範圍。

| 欄位 | 意義 |
| --- | --- |
| 有菜單 | 已取得且驗證成功的供餐資料。 |
| 官方不供餐 | 官方明確註記不供餐。 |
| 尚未公布 | 官方尚未提供完整資料，下次重跑會再查。 |
| 抓取／驗證失敗 | 來源連線或資料驗證失敗，下次補抓。 |
| 尚未檢查 | 尚未完成檢查，可能是執行中斷。 |
| 已發布 | 目前有效內容已獲伺服器成功確認，包含前次完成的資料。 |
| 有效資料待發布 | 資料已驗證，但尚未獲得發布成功確認。 |
| 耗時 | 該區或本次全程的實際耗時。 |

「本次發布成功」才是本輪實際上傳的校數；總結的「已發布」包含沿用的先前結果。使用 `--no-publish` 時，待發布校數可能大於零，這不代表下載失敗。

最後會列出待處理學校與原因。按 Ctrl+C 會保存進度、輸出全程總結，下次可接續；若參數、憑證或執行鎖在開始前就有問題，會直接顯示錯誤，不會進入逐區總結。

## 6. 參數對照

### 兩個入口共同支援

| 參數 | 預設／用途 |
| --- | --- |
| `--date YYYY-MM-DD` | 臺北時區當天。 |
| `--city 縣市` | 不指定時依名冊順序處理臺北、桃園、臺中；可重複指定。 |
| `--district 行政區` | 不指定時處理名冊全部行政區，可重複指定。 |
| `--registry 路徑` | `data/reference/active-elementary-schools.json`。 |
| `--no-publish` | 只處理本機，不上傳。 |
| `--refresh-all` | 重新查詢所選範圍，包括已完成學校。 |
| `--skip-ingredients` | 只抓菜色；省略則包含食材。 |
| `--timeout 秒數` | `20`；必須大於零。 |
| `--interval 秒數` | `1.2`；不得小於零，保留來源請求間隔。 |
| `--retries 次數` | `2`；不得小於零，限制暫時性錯誤的重試。 |
| `--workers 數量` | `2`；介於 1 至 4，所有工作共用全域請求間隔。 |
| `--help` | 顯示該入口的說明。 |

### 只有相容入口接受

| 參數 | 用途 |
| --- | --- |
| `--publish` | 啟用逐區發布；相容入口省略時只處理本機。 |
| `--resume` | 保留舊用法；目前預設就會接續進度。 |
| `--verify-and-build` | 保留舊用法；目前預設就會驗證並在全程結束後重建本機資料。 |

新入口不需要也不接受 `--publish`、`--resume` 或 `--verify-and-build`。相容入口不得同時使用 `--publish` 與 `--no-publish`，也不得同時使用 `--resume` 與 `--refresh-all`。

兩個入口均不使用 `--retry-failed`；直接重跑相同日期與模式即可。

## 7. 進度與資料位置

```text
data/reference/taichung-active-elementary-schools.json  臺中啟用名冊
data/reference/tainan-active-elementary-schools.json    臺南啟用名冊
data/reference/miaoli-active-elementary-schools.json    苗栗啟用名冊
data/reference/changhua-active-elementary-schools.json  彰化啟用名冊
data/reference/taipei-active-elementary-schools.json    臺北啟用名冊
data/reference/taoyuan-active-elementary-schools.json   桃園啟用名冊
data/reference/*-school-registry-report.json            城市名冊逐校核對報告
data/reference/fatrace-school-registry-raw/              名冊官方原始回應封存
data/reference/national-school-directory.json           教育部 115 學年度全臺學校名錄
data/reference/national-fatrace-elementary-schools.json 全臺國小 Fatrace ID 對照（僅備用，不抓取）
data/reference/city-service-catalog.json                 22 縣市服務狀態與國小數
data/reference/city-visibility.json                      公開縣市預設開關
data/reference/active-elementary-schools.json           三市合併啟用名冊
data/reference/school-refresh-groups.json               多縣市刷新批次

data/raw/fatrace-daily/YYYY-MM-DD/<學校代碼>/
  raw.json.gz                                         官方原始回應
  candidate.json                                      待驗證候選資料

data/parsed/schools/fatrace/<學校代碼>/YYYY-MM-DD.json  已驗證資料，SQLite 的來源真相

data/monitor/district-updates/YYYY-MM-DD/
  with-ingredients.json                               完整食材模式進度
  dishes-only.json                                    只抓菜色模式進度

data/lunch.db                                         本機 SQLite
dist/                                                 本機可部署快照
```

進度檔分開記錄抓取狀態、內容雜湊、已發布雜湊、發布時間及錯誤。不要為了補抓刪除進度檔，否則會失去避免重抓、重傳的依據。

兩種食材模式的進度檔分開，但原始候選檔位置共用；切換模式後可能因內容不同而重新查詢。

這套流程不以舊版 `data/raw/fatrace-daily/YYYY-MM-DD/report.json` 決定發布範圍，也不更新該報告。舊報告可能留有先前失敗狀態，請以逐區進度與最新中文總結判斷本次結果。尚無逐區進度的日期，首次執行會重新檢查；本機有資料不代表已自動登記為發布成功。

兩個入口共用鎖，不能同時執行；也不要同時啟動其他會改寫相同日期資料的抓取器。移動專案或改用另一台電腦時，須一併保留必要的進度與資料；發布憑證另以安全方式設定。

## 8. 常見問題

### 抓到很多學校，網站卻沒更新？

先確認指令是否開啟發布：新入口預設發布；相容入口必須有 `--publish`。再看中文總結的「已發布」與「有效資料待發布」，不能只看本機候選檔或舊全市報告。

### 有幾校 HTTP 500／502，是否要重抓全部？

不必。保留進度，稍後重跑相同日期與模式。成功資料仍會逐區發布，失敗學校下次補抓。官方來源錯誤不代表當天沒有供餐。

### 發布失敗，要重新下載嗎？

有效候選資料與進度都還在時，不必。重跑會重新驗證本機資料並補傳，只有缺少、無效或需重新查詢的資料才補抓。

### 全部已發布，但指令仍回報失敗？

可能是最後的本機 SQLite、JavaScript 檢查或靜態重建失敗。已發布結果會保留；修正錯誤後重跑，可再次重建，未變更的已發布資料不會重新上傳。

### 每校的日期來源網址是什麼？

三市共用同一個來源格式：`https://fatraceschool.k12ea.gov.tw/frontend/search.html?school=<School ID>&period=<YYYY-MM-DD>`。抓取器會保存這個公開查詢頁網址，並使用該頁背後的官方公開端點取得結構化菜單。

### 可以再加入其他縣市嗎？

可以，但不能只替換 `--registry`。必須先建立經核對的城市名冊，再同步調整合併名冊、刷新批次、網站後端驗證與前端縣市選單；未驗證的 School ID 不得直接加入。臺北、桃園、苗栗與彰化名冊可用 `python3 scripts/fetch_city_school_registries.py` 重新下載，也可用 `--city` 只更新指定縣市；腳本會完整取得清單、核對教育部 115 學年度代碼與校名，全部完成後才原子更新有效名冊。是否加入每日抓取仍由 `scripts/build_active_school_registry.py` 的收集範圍明確控制；目前重建結果只包含臺北、桃園與臺中。

全臺 22 縣市的國小與 Fatrace School ID 備用對照可用下列指令更新：

```sh
python3 scripts/fetch_national_fatrace_school_directory.py
python3 scripts/build_city_service_catalog.py
```

第一個指令會封存中央平臺的縣市、行政區與國小清單，逐筆以教育部代碼與校名核對；結果只寫入 `national-fatrace-elementary-schools.json`，絕不加入抓取或公開選單。第二個指令會以教育部全臺名錄及三市啟用名冊重建後台使用的 22 縣市服務目錄。公開縣市開關只控制前台顯示，不會改變抓取範圍；未進入 `active-elementary-schools.json` 的縣市不能在後台開啟。

## 9. 結束碼與開發檢查

| 結束碼 | 意義 |
| --- | --- |
| `0` | 所選範圍已完成；`--no-publish` 時只代表本機流程完成。 |
| `1` | 抓取、驗證、發布、本機重建或啟動檢查有失敗。 |
| `2` | 仍有尚未公布／未檢查學校；參數格式錯誤也可能使用此碼，請看錯誤訊息。 |
| `130` | 使用者按 Ctrl+C 中斷，已保存進度。 |

同時有失敗與尚未公布時，以 `1` 回報。指令非零結束不代表其他成功學校未發布，請看總結中的發布校數。

修改程式或文件後執行：

```bash
npm test
```

這個單一入口會依序完成 Python、Worker、TypeScript 與 `web/` JavaScript
語法檢查；全部通過時只顯示四類摘要，失敗時才展開該階段的完整診斷。
需要逐項輸出時可執行 `npm test -- --verbose`。

日常腳本發布的是午餐資料，透過既有網站的資料 API 寫入 D1 與 R2，不會重新部署整個網站程式，也不遞增網站版本。若要正式發布網站程式變更，需另依專案規則使用 `npm run build` 產生正式版本，不能把本機 `dist/` 重建當成已完成網站程式部署。正式建置已包含一次 SQLite 與靜態資產重建，不需要事先再單獨執行 `build_database.py` 或把 `dist/` 複製到 `public/`。相同來源的發布重試應沿用原版本與已驗證的部署封包；只有來源變動時才重新建置。


### 網站正式發布

1. 先同步既有 Site 最新原始碼，保留遠端自動化更新，再疊加本次變更。重用乾淨的工作副本與已安裝的套件。
2. 執行 `node --version`，確認 Node.js 為 22.13.0 以上且符合機器架構。套件缺失或依賴輸入變更時再安裝。
3. 執行 `npm test`，通過後執行 `npm run build`。若只需更新本機靜態快照，執行 `python3 scripts/build_static_site.py`，版本維持不變。
4. 使用已建置的封包打包發布，source helper 的 commands 傳空陣列，憑證由 stdin 傳入。保留版本與部署 ID，重試時沿用同一份封包。
5. 發布前確認 HTML、核心 CSS 和 JavaScript 的版本識別一致。發布後透過 HTTP 比對首頁與 `/api/version` 的 `version`、`buildNumber`、`releaseId`，並確認兩者都沒有長效快取。

## 10. 網站內容維護

### 午餐消息

`data/news/news.json` 保存已發布消息，首頁顯示最新兩則，`/news` 依臺北時區按月分組並提供月份與分類篩選。舊網址 `/news.html` 仍可使用。

`scripts/check_news_updates.py` 合併訂閱來源、已發布清單與 `data/news/reviewed.json`。30 天與筆數限制只用於尋找新消息。程式以正規化網址與標題去重，保留既有識別碼，排除封鎖網址，並沿用來源的實際發布日期。成功檢查會以原子方式更新資料與 `generatedAt`，失敗時保留原檔。相關測試為 `tests/test_news_archive.py` 和 `tests-worker/news-archive.test.mjs`。

### 繁體中文與 English

在 `web/` 維護繁中介面，於 `web/locales/en.js` 添加英文文字與句型。語言依序採用裝置選擇、瀏覽器支援語言及繁體中文。設定選回自動時會移除裝置的語言偏好。

- 固定介面文案使用完整字串對照。動態句型依中文插值順序使用編號，只有明列的 `labelSlots` 和 `dateSlots` 會翻譯插入值。
- 官方校名、菜名、食材、來源引文與家庭資料保留原文。在文字寫入後、節點附加前用 `LunchI18n.keep(elementOrTextNode)` 保護目前的文字節點。固定排除項目可用 `translate="no"`，英文文字一律以純文字呈現。
- 語系調整後，手動檢查桌面與行動版換行、第一個畫面的語言、鍵盤操作及填表途中切換語言。午餐小鎮的快取版本與測試要求見 `AGENTS.md`。

### 參考資料與本機產物

- 2026 年 8 月五份校園食材 CSV 統一收在 `校園登入食材平台_營養午餐/`。營養基準、作業指引與其他參考文件放在 `營養午餐參考資料/`。
- `dist/` 與 `public/` 由建置指令產生。需要單獨產生框架用的 `public/` 時，執行 `npm run prepare:assets`。
- 發布可重用同一工作副本。若需保留已完成的實驗版本，先保留 Git 提交，再清理展開的副本。

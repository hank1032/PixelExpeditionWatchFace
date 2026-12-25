# PixelExpeditionWatchFace 專案地圖

- **類型**：Wear OS 5+ Watch Face Format（WFF v2）純 XML 宣告式錶面專案（無執行期程式碼）
- **套件名稱**：`com.hank.watchface.pixelexpedition`（`minSdk = 34`）

## 核心檔案
| 檔案 | 職責 |
| :--- | :--- |
| `app/src/main/AndroidManifest.xml` | 宣告 Watch Face Format v2 與 `hasCode="false"` |
| `app/src/main/res/xml/watch_face_info.xml` | 錶面選單預覽圖與可編輯設定 |
| `app/src/main/res/raw/watchface.xml` | 錶面主定義（遠征 Pixel 版、7 段時間、世界地圖太陽點、繁中星期、即時秒數、準備度色條、6 個可自訂槽位、AOD 模式） |
| `app/src/main/res/drawable/` | `dial_bezel.png`、`world_map.png`、`sun_dot.png`、`icon_bell.png`、`icon_hr.png`、`icon_steps.png`、`icon_kcal.png`、`seg7_*.png`（`DSEG7 Modern`）、`preview.png` |
| `app/src/main/res/font/` | 內嵌戰術字體 `quantico_bold.ttf`、`quantico_reg.ttf` |
| `app/src/main/res/values/strings.xml` | 錶面與自訂槽位名稱（繁體中文） |
| `tools/generate_assets.py` | 產生基礎 PNG 素材；另含 `tools/ne_110m_land.geojson`（Natural Earth 110m 陸地邊界） |
| `.github/workflows/build-apk.yml` | GitHub Actions 自動編譯 Debug APK 並發布至 GitHub Releases |

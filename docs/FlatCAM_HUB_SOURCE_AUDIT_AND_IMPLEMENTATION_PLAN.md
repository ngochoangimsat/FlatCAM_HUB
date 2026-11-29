# FLATCAM_HUB — Báo cáo đánh giá mã nguồn và đặc tả triển khai cải tiến

**Ngày lập:** 28/11/2026  
**Repository:** https://github.com/ngochoangimsat/FlatCAM_HUB  
**Nhánh tham chiếu:** `main`  
**Baseline đã khảo sát:** `1cc7cea5896b4e0633fa6da1be21b68c41340afd`  
**Đối tượng sử dụng tài liệu:** AI coding agent / kỹ sư phát triển có quyền truy cập repository và môi trường build/test Windows.  
**Trạng thái:** Đặc tả bàn giao để triển khai; không phải chứng nhận đã sửa hoặc đã kiểm thử toàn bộ.

## 0. Chỉ thị thực hiện và yêu cầu không được vi phạm

Hãy trực tiếp đọc, sửa, kiểm thử, commit mã nguồn dự án. Không chỉ viết báo cáo hoặc đề xuất. Thực hiện lần lượt giai đoạn 1–5 dưới đây, chủ động giải quyết các vấn đề mới phát hiện. Không coi tài liệu mô tả là bằng chứng về chức năng thực tế; phải đối chiếu implementation, call sites, test và hành vi runtime.

**Mục tiêu cao nhất của chủ dự án: mọi chức năng phải hoạt động đúng, ổn định, nhanh và mượt; đặc biệt không được giật, đơ, lag khi pan trên giao diện hình vẽ. Mọi chức năng phải được kiểm thử.** Không được đánh đổi tính đúng đắn của gia công, khả năng tương thích project hay an toàn CNC để lấy tốc độ.

- Giữ nguyên mọi chức năng hiện có, bao gồm tính năng ít sử dụng, Tcl, định dạng tệp, lưu/đọc project, thông số gia công, bản dịch, editor, tools database, postprocessors và đóng gói. Không tự ý bỏ chức năng chỉ để làm test pass hoặc giảm thời gian render.
- Không viết lại đồng loạt khi chưa có baseline test. Ưu tiên thay đổi nhỏ, tương thích ngược, có thể bisect và rollback.
- Không tự ý đổi ngôn ngữ, bỏ PyQt6, bỏ VisPy hoặc Matplotlib Legacy, hoặc ép mọi máy dùng một backend render.
- Không bỏ qua, mock giả kết quả, hạ ngưỡng kiểm thử để đạt PASS. Nếu chức năng không được hỗ trợ, phải báo rõ, không xuất đường dao sai hoặc báo thành công giả.
- Không thực hiện thử nghiệm chuyển động trên máy CNC đang nối thật nếu chưa có môi trường an toàn và sự cho phép riêng. Mặc định sử dụng simulator, dry-run và fixtures.
- Không tuyên bố hoàn thành nếu chưa có bằng chứng chạy test. Nếu thiếu GPU, Windows, thư viện hay phần cứng, ghi trạng thái BLOCKED và lệnh tái hiện, không đánh dấu PASS.
- Tự động chạy kiểm thử sau mỗi nhóm thay đổi; sửa regression trước khi tiếp tục. Tiếp tục làm việc qua các giai đoạn khi điều kiện nghiệm thu đạt; không chỉ dừng ở tạo skeleton hoặc tài liệu.

## 1. Phạm vi và độ tin cậy của đánh giá ban đầu

Cây repository baseline gồm 1.122 entry (bao gồm thư mục), 1.058 tệp, 261 tệp Python, tổng dung lượng mã nguồn Python 6.309.101 byte. Cây Git: `b8c654b70c1a028bc24bfdc32fe6aa7ae9af420a`. Commit baseline có message `Comprehensive quality audit: fix all SyntaxWarnings, Excellon key, and add full tool/editor test suite to CI`.

Lần rà soát ban đầu đã kiểm kê toàn bộ cây và truy xuất khoảng 50 tệp chính, kiểm tra các đoạn triển khai quan trọng; chưa đọc từng dòng của 261 tệp, chưa clone/build/chạy test toàn ứng dụng. Các phát hiện bên dưới phân biệt lỗi tĩnh đã xác nhận và rủi ro cần kiểm chứng. AI nhận bàn giao phải rà soát lại HEAD hiện tại, đọc toàn bộ mã nguồn ứng dụng, kiểm tra các thay đổi sau baseline và cập nhật báo cáo. Không giả định lỗi cũ vẫn còn nếu HEAD đã thay đổi.

Kết nối GitHub trước đó đọc được repository nhưng thao tác tạo nhánh bị từ chối HTTP 403 `Resource not accessible by integration`. Chưa tạo nhánh, chưa commit, chưa push bất kỳ bản sửa nào. Không có kết quả thực thi test đáng tin cậy từ phiên đánh giá; không coi thông báo tiến độ trước đó là bằng chứng test pass.

### 1.1. Kiểm kê mã nguồn theo phân hệ

| Phân hệ | Số tệp Python | Byte |
|---|---:|---:|
| appTools | 34 | 1.830.951 |
| appGUI | 80 | 1.190.984 |
| Root | 14 | 1.146.073 |
| appEditors | 6 | 730.768 |
| appObjects | 10 | 528.961 |
| appParsers | 9 | 345.149 |
| tclCommands | 68 | 272.875 |
| preprocessors | 21 | 160.175 |
| appCommon | 4 | 49.556 |
| descartes | 2 | 2.402 |
| tools | 13 | 51.207 |

Tệp lớn cần ưu tiên phân tích: `app_Main.py` (507.949 B, khoảng 10.985 dòng), `camlib.py` (375.509 B, khoảng 8.890 dòng), `appEditors/AppGerberEditor.py` (284.679 B), `appGUI/MainGUI.py` (237.235 B), `appTools/ToolNCC.py` (222.344 B), `appEditors/AppExcEditor.py` (200.130 B), `appEditors/AppGeoEditor.py` (197.156 B), `appGUI/GUIElements.py` (166.274 B), `appTools/ToolIsolation.py` (161.925 B), `appDatabase.py` (158.533 B), `appTools/ToolPaint.py` (148.283 B), `appObjects/FlatCAMGeometry.py` (146.094 B).

## 2. Kiến trúc hiện tại

Ứng dụng Modular Monolith Python/PyQt6, sử dụng Qt signals/slots, Shapely/GEOS, R-tree, OR-Tools, VisPy/OpenGL và Matplotlib Legacy. Kiến trúc vật lý đã chia nhóm chức năng, nhưng dependency giữa domain, UI và infrastructure chưa được cô lập.

```mermaid
flowchart TD
    A[FlatCAM.py] --> B[app_Main.App]
    B --> C[appGUI / appEditors]
    B --> D[appTools / Tcl commands]
    B --> E[AppObject / ObjectCollection]
    C --> E
    D --> E
    E --> F[Gerber / Excellon / Geometry / CNCJob]
    F --> G[appParsers]
    F --> H[camlib.Geometry / CNCjob]
    G --> H
    H --> I[Shapely / GEOS / R-tree / OR-Tools]
    H --> J[preprocessors]
    J --> K[G-code]
    H -. dependency on app and canvas .-> B
    B --> L[QThread Workers / Multiprocessing Pool]
```

| Module | Trách nhiệm hiện tại | Nhận xét |
|---|---|---|
| FlatCAM.py | Bootstrap Qt, frozen runtime, DLL, diagnostics | Kiểm tra phiên bản Python cũ và không khớp requirements/CI cần rà soát |
| app_Main.py | App lifecycle, import/export, settings, events, project, Tcl, scheduler | God Object; khoảng 251 khai báo hàm/phương thức gồm hàm lồng nhau |
| camlib.py | Geometry, aperture macros, CAM, optimization, G-code generation/parsing/plotting | God module; phụ thuộc Qt, App và canvas |
| appObjects | Object factory/model, project object, UI coupling | Cần tách domain state khỏi widget/render state |
| appParsers | Gerber, Excellon, DXF, SVG, PDF, HPGL2, Font | Gerber/Excellon kế thừa Geometry; chưa thuần xử lý dữ liệu |
| appTools | Isolation, NCC, Drilling, Milling, Cutout, Paint, Panelize, v.v. | Nhiều lớp vừa là QWidget vừa là parser/geometry |
| appEditors | Gerber, Excellon, Geometry, Text, G-code editor | Logic chỉnh sửa và UI lớn, cần kiểm thử thao tác và undo/redo nếu có |
| appGUI | MainGUI, preferences, canvas, render | Trọng điểm hiệu năng pan/zoom |
| appWorker/Stack/Pool | QThread, multiprocessing | Vòng đời, hủy và ownership cần cải tiến |
| preprocessors | Mã hóa G-code theo controller | Plugin registry có ABC, cần contract test từng profile |
| tclCommands | Automation và script | Giữ nguyên tên lệnh, tham số và kết quả tương thích |
| defaults/appDatabase | Settings và thư viện dao | Cần schema/validation/migration |
| tools/.github | Test, audit, build, release | Đã có nền tảng nhưng chưa đủ kiểm thử chức năng |

### 2.1. Các năng lực CAM hiện có cần bảo toàn

- `camlib.Geometry`: `flatten`, `isolation_geometry`, `clear_polygon`, `clear_polygon2`, `clear_polygon3`, boolean/transform, import/export hình học.
- `camlib.CNCjob`: `optimized_ortools_meta`, `optimized_ortools_basic`, `optimized_nearest_neighbor`, `optimized_travelling_salesman`, `geo_optimized_rtree`, `geometry_tool_gcode_gen`, `generate_from_excellon_by_tool`, `generate_from_multitool_geometry`, `generate_from_geometry_2`, `create_gcode_multi_pass`, `gcode_parse`, `excellon_tool_gcode_parse`, `plot2`.
- `ToolIsolation`, `ToolNCC`, `ToolDrilling`, `ToolMilling`, `ToolCutOut`, `ToolPaint`, `ToolPanelize`, `ToolDblSided`, `ToolRulesCheck`, `ToolCalibration`, `ToolEtchCompensation`, `ToolSolderPaste`, toàn bộ các Tool còn lại.
- Height map, Voronoi/bilinear, auto-level/probing và serial interface trong `FlatCAMCNCJob.py` cần kiểm thử chức năng thực tế theo phạm vi hỗ trợ, không suy đoán đã hỗ trợ toàn diện.
- Mục tiêu hiện tại là PCB CAM và 2D/2.5D, không tự biến thành CAM bề mặt 3D hoặc 5/6 trục; nếu chưa có triển khai thì ghi rõ. Không nhầm offset bán kính dao tại CAM với G41/G42 runtime controller.

## 3. Danh sách phát hiện và nhiệm vụ sửa

Mọi số dòng dưới đây tương ứng baseline, có thể thay đổi khi HEAD mới hơn. Dùng URL `https://github.com/ngochoangimsat/FlatCAM_HUB/blob/1cc7cea5896b4e0633fa6da1be21b68c41340afd/<path>#L<line>` để đối chiếu.

| ID | Mức | Trạng thái đánh giá | Vị trí và yêu cầu |
|---|---|---|---|
| SEC-01 | P0 | Xác nhận `eval` không giới hạn; chưa exploit/test | `camlib.py:145–217`, `ApertureMacro.parse_content`: dữ liệu macro từ Gerber đi vào `eval`. Thay bằng parser biểu thức số đúng grammar Gerber; cấm call, attribute, import, comprehension; giới hạn độ dài, độ sâu, tài nguyên, số hữu hạn. Thay thế token biến chính xác, không thay `$1` nhầm `$10`. |
| SEC-02 | P0 | Xác nhận nhiều call sites | `camlib.py:4070,5820,6530,6540`; `app_Main.py:161,333,1715,4350,5053,5075`; `FlatCAMGeometry.py`, `ToolIsolation.py`, `ToolNCC.py`, `ToolPaint.py`, `ToolDblSided.py`, `AppGeoEditor.py`, `defaults.py`, `appDatabase.py`, Tcl. Audit toàn repo `eval/exec`, phân loại dữ liệu và chức năng scripting có chủ đích. Không vô hiệu hóa Tcl hợp lệ; không dùng `literal_eval` thay thế bừa bãi nơi cần phép tính số. |
| GCO-01 | P0 | Xác nhận logic thiếu modal state | `camlib.py:6494–6675`, `6676–6853`: dùng một biến `G`, X/Y tuyệt đối, không xử lý đầy đủ G90/G91, units, planes, work offsets, canned cycles, compensation. Tạo parser/interpreter chung; báo unsupported rõ nếu không thể diễn giải an toàn. |
| GCO-02 | P0 | Xác nhận ghi đè word | `camlib.py:6487–6492`: `codes_split` lưu dictionary một giá trị mỗi chữ. `G21 G90 G17 G0 X10 Y20` làm mất các G trước đó. Lexer trả danh sách word, phân nhóm modal; bảo toàn các G/M hợp lệ cùng block; phân tích comment và báo lỗi xung đột. |
| GCO-03 | P0 | Xác nhận thiếu nhánh R trong hai parser | Cung G2/G3 đang lấy trực tiếp I/J; hỗ trợ R dương/âm theo dialect, I/J thiếu thành phần hợp lệ, full circle, G90.1/G91.1 nếu profile hỗ trợ. Không âm thầm bỏ arc. |
| GCO-04 | P1 | Rủi ro cần test | `gcode_parse`/`excellon_tool_gcode_parse`: phân loại cut/travel theo Z và G; thay đổi motion mode không đổi Z có thể làm một polyline mang sai kind. Kiểm tra XY+Z đồng thời, laser spindle, drill circle và thời điểm cập nhật vị trí. |
| PRJ-01 | P1 | Xác nhận đường return bỏ qua reset | `app_Main.py:10680–10840`: đặt `block_autosave=True`, trả về sớm khi lỗi đọc/parse. Dùng `try/finally`, phục hồi trạng thái cũ, UI title và trạng thái load phù hợp. |
| PRJ-02 | P1 | Xác nhận restore không transactional | `app_Main.py:10753–10840`: xóa project cũ trước khi restore tất cả object, không kiểm tra `new_object` trả fail; `app_inst.log(...)` có thể gọi logger sai; có thể báo success khi thiếu object. Decode/validate/stage/commit/rollback; fail không làm mất project cũ. |
| PRJ-03 | P1 | Rủi ro cần test | `save_project` `app_Main.py:10851+`: cơ chế temp file + verify + `os.replace` là cải tiến tốt, giữ lại. Khi save lỗi kiểm tra `save_in_progress` và timer; khóa chống save chồng, temp file duy nhất, cleanup, lỗi I/O, shutdown. |
| PRJ-04 | P1 | Rủi ro cần test | `_project_pending_plots`, `_project_loading`, `_project_shape_pool_saved` và `on_object_plotted`: restore bị lỗi hoặc cancel không được để pending count/pool/autosave treo. Dùng batch generation ID và finally. |
| RND-01 | P1 | Xác nhận gọi plot hai lần | `appObjects/AppObject.py:451–459`: `if cncjob ...; if gerber ...; else ...` khiến CNCJob gọi plot hai lần. Sửa `if/elif/else`, test đúng một lần, đúng plot kind. |
| THR-01 | P1 | Xác nhận `terminate()` | `appWorkerStack.py:34–36`: destructor dùng QThread.terminate. Thay explicit shutdown có cancel, quit, wait theo timeout, quản lý ownership; không block GUI chờ vô hạn, không phá Qt object giữa worker. |
| THR-02 | P1 | Xác nhận cờ hủy dùng chung | `app_Main.py:5771–5786`: `abort_flag` toàn cục, reset lúc idle. Task ID, Project ID/generation, cancellation token riêng, trạng thái pending/running/cancelling/cancelled/completed/failed. Kết quả cũ không được ghi vào project mới. |
| THR-03 | P1 | Cần phân tích call sites | `AppObject.new_object`, `appWorker`, `appTools`, `appEditors`, render: xác minh thread affinity của Qt object, GUI mutation, signal ordering, startup race, queued tasks, shared mutable geometry, pool shutdown. Worker chỉ tính toán dữ liệu, main thread cập nhật UI. |
| THR-04 | P2 | Xác nhận stub, chưa biết active | `appPool.py`: `WorkerPool.add_task` bỏ task truyền vào, gọi `func1()` thử nghiệm. Tìm usages, loại bỏ nếu thực sự dead code hoặc triển khai đầy đủ, không thay thế worker production mù quáng. |
| ARC-01 | P1 | Xác nhận coupling | `camlib.py:528–558`: `Geometry.__init__` dùng `self.app.defaults`, `self.app.decimals`, `self.app.plotcanvas`. Tách pure geometry/domain và Qt adapter; test chạy khi không import Qt, không cần QApplication. |
| ARC-02 | P1 | Xác nhận đa kế thừa | `ToolIsolation(AppTool, Gerber)`, `NonCopperClear(AppTool, Gerber)`, `ToolPaint(AppTool, Gerber)`, `ToolDrilling/ToolMilling(AppTool, Excellon)`. Tách services/algorithm và UI theo composition; UI/Tcl gọi cùng use case. |
| ARC-03 | P2 | Xác nhận module lớn | `app_Main.py`, `camlib.py`, editors, tools. Tách theo responsibility, giữ facade tương thích; không chỉ chuyển code sang tên file mới mà không giảm coupling. |
| QT-01 | P2 | Xác nhận monkey patch rộng | `qt6_compat.py`: quét và sửa lớp/enum QtCore/QtGui/QtWidgets; thay từng nhóm bằng PyQt6 API chuẩn, giảm patch toàn cục, kiểm thử VisPy và cả hai backend. |
| CFG-01 | P1 | Rủi ro | Tham số, units, tolerance, tool database và defaults dựa trên dict/string keys. Chuẩn hóa schema/type, conversion, NaN/Inf, giá trị min/max, lỗi rõ; tránh sai kích thước inch/mm và bù dao hai lần. |
| CI-01 | P1 | Xác nhận | `tools/comprehensive_codebase_audit.py:93`: `scan_files()` trả lỗi nhưng entry point không exit nonzero. Lỗi syntax và policy bắt buộc phải fail CI; lập allowlist cụ thể cho legacy nếu cần, không bỏ qua toàn bộ. |
| CI-02 | P1 | Xác nhận | `tools/test_all_tools_and_editors.py:65`: fallback run exception chỉ WARN rồi PASS; khởi tạo không đồng nghĩa test chức năng. Sửa false PASS, tách smoke/functional tests. |
| CI-03 | P1 | Xác nhận | `.github/workflows/build_release.yml`: chưa gọi `tools/test_cncjob_pipeline.py`, `tools/test_project_load.py`. Bổ sung và cải thiện tính quyết định; dùng điều kiện hoàn thành/tín hiệu thay sleep cố định; test timeout và fail. |
| CI-04 | P2 | Xác nhận | `requirements.txt` nhiều dependency không khóa; CI dùng Python 3.12, entry point quảng bá Python >=3.5 không phù hợp. Lock dependency đã kiểm thử theo nền tảng; tài liệu phiên bản support chính xác. |
| CI-05 | P2 | Xác nhận | `build_release.yml` cố định tag `v8.995` dù trigger tag khác; ngưỡng kích thước 200 MB nhưng message 400 MB. PR/branch chỉ build artifact, release theo tag thực tế, sửa thông báo và kiểm tra artifact có ý nghĩa. |
| PERF-01 | P0 mục tiêu sản phẩm | Chưa benchmark | Pan/zoom lag, freeze hoặc stutter: đo và tìm bottleneck thực tế; mục 6 là đặc tả bắt buộc. Không kết luận nguyên nhân chỉ từ tệp lớn. |

P0 = vấn đề có thể ảnh hưởng an toàn/tính đúng đắn của gia công, bảo mật hoặc yêu cầu trải nghiệm bắt buộc; P1 = lỗi/rủi ro lớn; P2 = cải tiến cấu trúc/quy trình. Các mức này là đề xuất ưu tiên của báo cáo.

### 3.1. Ví dụ tái hiện G-code

```gcode
G21 G90 G17
G0 X10 Y10
G91
G1 X5 Y0 F100
G1 X5 Y0
```

Vị trí cuối đúng là X20 Y10 (mm), không phải X5 Y0. Test thêm nhiều G word trên một block, thay đổi units giữa chương trình, modal motion khi không lặp G1, chuyển nhanh/cắt cùng Z, arc CW/CCW và R/IJ, full circle, block có comment, M word, đường dao có tọa độ âm. Với dialect chưa hỗ trợ G54–G59, G28, G53, G81/G83, G41/G42, G43/G49, macro/probing, phải xác định rõ phạm vi hỗ trợ: triển khai nếu cần cho luồng hiện có hoặc từ chối/mô tả hạn chế, không hiển thị sai như đã diễn giải thành công. Không tự ý thay đổi semantics Mach3/GRBL.

## 4. Kiến trúc đích và nguyên tắc chuyển đổi

Đây là kiến trúc tham chiếu, không bắt buộc di chuyển vật lý mọi tệp ngay. Domain và CAM Engine không được import Qt, không dùng `self.app` toàn cục, không phụ thuộc canvas, không tạo widget hoặc side effect I/O không cần thiết. Infrastructure/presentation phụ thuộc abstraction/domain, không đảo ngược chiều phụ thuộc.

```text
flatcam/
  application/        # controllers, use cases, command bus, project orchestration
  domain/             # project, geometry, units, tool, operation, CNC job
  cam_engine/         # isolation, pocket/NCC, contour, drilling, optimization
  toolpath/           # intermediate motion model, planning, validation
  gcode/              # lexer, interpreter, dialect profiles, postprocessors
  infrastructure/     # CAD parsers, storage, settings, task scheduler
  presentation/       # PyQt6, editors, canvas, render adapters
  integration/        # ICAR CNC Hub adapter, interchange contracts
  ...
tests/
  unit/
  integration/
  regression/
  performance/
  fixtures/
  security/
```

Giữ facade của `camlib`, `appObjects`, `appTools`, Tcl và plugin cũ cho tới khi mọi call site đã chuyển đổi và test pass. Định dạng `.FlatPrj` cũ phải đọc được, nếu thay schema cần version/migration, round-trip và backup. Không yêu cầu user tự chuyển project hàng loạt.

### 4.1. Toolpath IR

Tách mô hình motion khỏi string G-code. Dùng kiểu dữ liệu rõ, bất biến khi phù hợp, canonical unit (đề xuất mm), lưu provenance (operation ID, tool ID, source geometry/line), trạng thái modal và dialect metadata. Ví dụ `RapidMove`, `LinearMove`, `ArcMove`, `ToolChange`, `SpindleStart/Stop`, `ProbeMove`, `Dwell`, `ProgramEnd`; cần có cách bảo toàn semantic sự kiện chưa hiểu hoặc báo lỗi, không silently drop. IR phải biểu diễn được các chức năng đang dùng trong postprocessors hiện có, bao gồm chế độ laser/dispense khi áp dụng.

```mermaid
flowchart LR
    CAD[CAD input] --> GEO[Validated geometry]
    GEO --> CAM[CAM operations]
    CAM --> IR[Toolpath IR]
    IR --> V[Toolpath validator]
    V --> P[Dialect postprocessor]
    P --> GC[G-code]
    V --> PRE[Preview / simulation]
    GC --> RE[Independent parse / round-trip verification]
    RE --> COMP[Compare semantic motions]
```

Validator: finite coordinates, positive feeds where needed, depth/stepdown, safe travel/retract, arc consistency, tool diameter/radius, units, work/machine frame, declared stock and clamp/exclusion areas, bounds theo machine profile nếu có. Không quảng cáo validator 2D là kiểm tra va chạm 3D đầy đủ. Nếu không có thông tin máy thì chỉ kiểm tra được các invariant đã biết.

## 5. Kế hoạch thực hiện 5 giai đoạn

### Giai đoạn 1 — Baseline, sửa lỗi nghiêm trọng, ổn định ứng dụng

1. Kiểm tra `git status`, HEAD, remote, diff uncommitted. Không ghi đè công việc người dùng; nếu có thay đổi hợp lệ của user, bảo toàn và commit baseline khi được giao quyền phù hợp. Nếu clean thì commit hiện tại đã là baseline; không tạo commit rỗng chỉ để lấy SHA. Tạo nhánh `refactor/cam-architecture-phases-1-5` hoặc các nhánh nhỏ theo giai đoạn, không force push.
2. Kiểm kê chức năng từ menu, action, toolbar, object methods, Tcl registry, tools/editor/preprocessors, fixtures. Tạo `docs/FUNCTIONAL_INVENTORY.md` và test matrix. Chạy test/build hiện có trước sửa; ghi lỗi tồn tại trước baseline.
3. Đo baseline hiệu năng pan/zoom/render/project/CAM theo mục 6 trước khi tái cấu trúc. Nếu baseline không chạy được, xử lý nguyên nhân và ghi rõ điều kiện đo.
4. Sửa SEC-01/02, GCO-01/02/03/04 theo phạm vi dialect; giữ các profile đặc thù (HPGL, Roland, laser, solderpaste) bằng adapter/test, không thay parser chung làm hỏng chúng.
5. Sửa PRJ-01/02/03/04, RND-01, CI-01/02/03. Thêm regression tái hiện lỗi trước khi sửa và kiểm tra pass sau sửa.
6. Audit exception handling, resource cleanup, no false success. Thử mở tệp hỏng, project thiếu object, fail save, cancel, restart. Các thay đổi logic CAM phải có expected output.
7. Commit từng cụm, lưu test evidence. Gate: không còn P0 đã xác định mà chưa xử lý hoặc ghi blocker rõ; test mới + test cũ pass; không mất chức năng, không regression pan/zoom.

### Giai đoạn 2 — Test toàn diện, scheduler, hiệu năng và tham số

1. Thiết lập pytest hoặc unittest phù hợp, fixtures định danh, golden output canonical và property tests khi thích hợp. Tách smoke tests khỏi correctness tests. Thêm test chức năng cho mọi tool/editor/parser/Tcl/postprocessor trong inventory.
2. Tạo scheduler với task ID, generation ID, token riêng, progress có giới hạn tần suất, exception/result signal, shutdown kiểm soát. Tránh stale result, thread leaks, unbounded queue, thread unsafe GUI; sử dụng process pool có giới hạn và lifecycle rõ. Đo IPC overhead khi serialize Shapely; chỉ dùng process khi thực sự có lợi.
3. Chuẩn hóa units/settings/tool parameters, kiểm tra finite/range và cross-field constraints. Thêm test chuyển đổi inch/mm và round-trip project.
4. Hoàn thiện profiling và tối ưu canvas theo mục 6. Đưa benchmark replay và report vào repository. Đo từng backend trên Windows thực, không lấy offscreen CI làm bằng chứng GPU mượt.
5. Khóa phiên bản dependency; matrix CI cho Python/OS được công bố hỗ trợ. Kiểm thử Windows installer, frozen runtime, Tcl, OR-Tools, GDAL, GEOS, Qt plugin, VisPy và fallback Legacy. Không release tự động từ PR.
6. Gate: functional inventory không còn mục không có test plan; mọi chức năng đã triển khai phải có test thực thi và expected result, test không skip âm thầm; test/perf gate mục 6 và 7 pass hoặc blocker được ghi chính xác. Commit.

### Giai đoạn 3 — Tách lớp kiến trúc mà không mất chức năng

1. Tách pure geometry/boolean/offset/flatten/spatial indexing khỏi `camlib.Geometry` và Qt. Dùng explicit config/context nhỏ, progress callback/token thay vì `self.app`.
2. Tách algorithm services của Isolation, NCC, Paint, Drilling, Milling, Cutout, Panelize, DblSided và các công cụ khác. UI chỉ thu thập/validate tham số, gọi use case, trình bày result; Tcl gọi chung service. Xử lý từng tool có test parity trước khi chuyển tiếp.
3. Tách `ProjectService`, `ImportService`, `ExportService`, `SettingsService`, `ObjectRepository`, `TaskScheduler`, `ApplicationController` khỏi `app_Main.py`; giữ facade cũ, ổn định API và tránh circular import.
4. Tách render model/cache khỏi domain geometry; đồ họa chỉ đọc snapshot đã công bố. Từng editor có state model và command rõ, bảo toàn selection, snapping, transform, undo/redo nếu có.
5. Thu hẹp `qt6_compat.py` bằng API Qt6 chuẩn; kiểm thử cả VisPy và Legacy. Không trộn refactor đổi tên với thay đổi thuật toán lớn trong một commit.
6. Gate: pure engine test chạy không QApplication và không import PyQt6; UI/Tcl parity, save/load backward compatibility, benchmark không regression; không bỏ module cũ trước khi tất cả usages chuyển. Commit.

### Giai đoạn 4 — Toolpath IR, validator, G-code và postprocessors

1. Định nghĩa IR, schema/version, invariant, modal state, coordinate/units contract, adapter cho luồng legacy. Viết test round-trip parser → IR → postprocessor → parser độc lập hoặc reference expected semantics.
2. Chuyển lần lượt generator geometry đơn dao, đa dao, Excellon drill, slot/milling, multipass, isolation/NCC/paint/cutout và các operation hiện có. So sánh kết quả với baseline theo semantic, tolerance hình học và quy trình gia công; không chỉ so chuỗi G-code.
3. Tích hợp validator trước export, kiểm tra work/machine coordinate khi thông tin đủ; cảnh báo/lỗi theo mức độ rõ ràng. Không xuất job invalid dưới dạng thành công.
4. Preview và export lấy cùng IR; có independent reparse của G-code xuất để phát hiện postprocessor sai. Giữ khả năng hiển thị job nhập ngoài, nêu rõ unsupported dialect. Render cache tách khỏi IR.
5. Kiểm thử tất cả preprocessors thực có trong repository: default, Default_no_M6, GRBL_11_no_M6, grbl_11, GRBL_laser, Marlin, Marlin_laser_FAN_pin, Marlin_laser_Spindle_pin, Toolchange_Custom, Toolchange_Manual, Toolchange_Probe_MACH3, Berta_CNC, ISEL_CNC, ISEL_ICP_CNC, Repetier, Roland_MDX_20, Paste_1, Z_laser, hpgl, line_xyz (đối chiếu inventory mới). Kiểm tra header, units, modal, retract, toolchange, spindle/laser/dispense, probe, program end theo dialect. Không giả định G-code của mọi controller giống nhau.
6. Gate: golden toolpath geometry và G-code semantic pass; test no unsupported silent drop, safe travel theo thông số, preview/export nhất quán; kiểm thử hiệu năng IR/preview. Commit.

### Giai đoạn 5 — Tích hợp ICAR_CNC_HUB và hoàn thiện sản phẩm

1. Đọc repository `https://github.com/ngochoangimsat/ICAR_CNC_HUB` nếu được cấp quyền. Xác định API, version, G-code dialect, machine profile, job import, controller capabilities thật sự; không suy đoán interface và không sửa repo thứ hai nếu chưa được phép.
2. Ưu tiên integration độc lập qua file G-code và job manifest có schema version; tùy capability thật có thể thêm CLI headless hoặc IPC/API local. Manifest đề xuất: job ID, units, coordinate frame, stock, tool list, operations, safe Z, feed/spindle, machine profile, bounds, program hash, validation warnings. Xác định WCS/MCS, origin, probing, precision; tránh bù dao hoặc chuyển đổi units hai lần.
3. Tạo postprocessor ICAR CNC phù hợp dialect đã xác nhận, golden fixtures và integration contract test. Chỉ dùng chức năng controller hỗ trợ (GRBL/FluidNC/Bitsensor/RnR/Zmotion nếu phù hợp); chưa xác nhận thì từ chối profile/đánh dấu pending.
4. Test bằng simulator/dry-run; xác minh G31/probing, safe Z, toolchange và các command cần thiết theo capability. Không tự ý gửi lệnh đến máy thật. Không gắn nhãn hỗ trợ 4/5/6 trục nếu CAM chưa triển khai.
5. Hoàn thiện docs người dùng, kiến trúc, API, migration, build/install, test report, benchmark report và changelog. Kiểm tra clean installation/upgrade, translation, Windows rendering.
6. Gate cuối: tất cả giai đoạn đã nghiệm thu, clean build, installer chạy, functional/performance regressions pass, không có P0/P1 chưa xử lý trừ blocker được chủ dự án chấp thuận rõ. Tạo PR đầy đủ bằng chứng. Chỉ merge main khi kết quả và quyền merge được xác nhận.

## 6. Đặc tả bắt buộc về hiệu năng và độ mượt Canvas

### 6.1. Phạm vi

Pan là ưu tiên đặc biệt, nhưng phải kiểm tra cả zoom, zoom-to-fit, selection/hover, grid, ruler/HUD, bật/tắt layer, redraw, edit/drag, toolpath preview, resize, chuyển tab và thao tác trong lúc CAM đang tính toán. Kiểm tra VisPy/OpenGL (`appGUI/PlotCanvas.py`, `VisPyCanvas.py`, `VisPyVisuals.py`, `VisPyTesselators.py`, `VisPyPatches.py`) và Matplotlib Legacy (`PlotCanvasLegacy.py`), event handlers trong `app_Main.py`, `MainGUI.py`, editors, ObjectCollection và `AppObject`.

**Nguyên tắc:** trong pan/zoom thuần camera, không tái tính CAM, không buffer/union polygon, không tessellate lại toàn scene, không parse lại G-code, không truyền toàn bộ dữ liệu hình học giữa process, không tái tạo toàn bộ GPU buffer hoặc artists mỗi mouse move. Chỉ cập nhật camera/view transform và những overlay thực sự thay đổi. Khi cần redraw, sử dụng invalidation/caching có điều kiện; không làm mất geometry chính xác.

### 6.2. Đo trước khi tối ưu

- Ghi hardware: CPU, RAM, GPU/driver, màn hình/refresh rate/DPI, Windows version, Python, Qt, Shapely, VisPy, Matplotlib, backend, power mode. Đo trên máy Windows của chủ dự án và ít nhất một môi trường tương đương nếu có. Không giả định mọi GPU đạt cùng FPS.
- Thu thập thời gian frame thực tế bằng instrumentation tại event input, camera update, render/draw/swap hoặc proxy phù hợp; phân biệt frame submit với frame thực sự hiển thị. Đo mouse-event-to-visible-update nếu khả thi, event-loop heartbeat, dropped frames, CPU/GPU time, RSS/peak memory, số lần geometry computation/tessellation, buffer upload, draw calls, cache hit và queue depth.
- Dùng `time.perf_counter_ns`, Qt timer heartbeat, cProfile/py-spy hoặc công cụ profiler phù hợp; ETW/GPU profiler khi có. Không bật logging mỗi frame trong benchmark chính; ghi số liệu tổng hợp. Khởi động nóng/lạnh tách riêng, chạy tối thiểu 5 lần, báo median/p95/p99/max, không chỉ FPS trung bình.
- Tạo fixture deterministic S/M/L/XL: ví dụ ~1k/10k/100k/1M vertices tổng đã render, kết hợp Gerber/Excellon/Geometry/CNCJob, nhiều layer và đường dao. Ghi thêm số primitives, segments, objects, tools, diện tích/bounds. Các con số là đề xuất khởi đầu; calibrate phù hợp PCB thực tế và ghi manifest chính xác.
- Dùng project thật có sẵn `excams/altium/VoltageRegulator.FlatPrj`, `excams/proteus/SinWave_1KHz.FlatPrj`, mở Gerber/DRL gốc và tạo job lớn. Thêm board phức tạp từ fixture được phép, synthetic stress với seed cố định.
- Replay cùng chuỗi pan kéo dài 10–30 giây, zoom liên tục quanh cursor, toggle/select, resize; thử idle và đang có tác vụ CAM. Không đo chỉ đoạn pan ngắn hoặc project rỗng.

### 6.3. Chỉ tiêu nghiệm thu đề xuất, phải xác nhận trên máy tham chiếu

Chủ dự án yêu cầu không giật/đơ/lag; các ngưỡng dưới đây là cách lượng hóa đề xuất do báo cáo đặt ra, không phải số liệu đã đo hay ngưỡng đã được chủ dự án phê duyệt. Không được hạ ngưỡng để che regression. Nếu phần cứng hạn chế, ghi rõ và thống nhất phạm vi dữ liệu/máy hỗ trợ trước khi nghiệm thu.

| Chỉ số | Mục tiêu VisPy/OpenGL S/M | Mục tiêu L / tải nặng | Legacy fallback |
|---|---|---|---|
| Pan/zoom frame rate trên màn hình 60 Hz | Gần 60 FPS, median frame <=16,7 ms | >=30 FPS khi cần LOD hợp lý | Ưu tiên >=30 FPS trên S/M |
| p95 frame time | <=25 ms | <=40 ms | <=40 ms trên S/M |
| p99 frame time | <=50 ms | <=80 ms | <=80 ms trên S/M |
| Frame stall đơn lẻ trong pan ổn định | Không >100 ms | Không >150 ms | Không >150 ms trên S/M |
| Input-to-visible latency p95 | <=50 ms | <=80 ms | <=80 ms |
| UI event-loop heartbeat delay p95 khi CAM chạy | <=50 ms | <=80 ms | <=80 ms |
| Tính toán CAM/tessellation toàn scene trong pan thuần | 0 | 0 | 0 |
| Upload toàn geometry khi chỉ đổi camera | 0 nếu scene unchanged | 0 nếu scene unchanged | Không tái tạo toàn bộ artists |
| Memory tăng sau 100 chu kỳ pan/zoom và 20 lần open/close project | Không tăng không giới hạn; sau warm-up quay về vùng ổn định; đo RSS và cache | Tương tự | Tương tự |

XL là stress test: không crash, không freeze kéo dài, có progress/cancel, tải bộ nhớ có giới hạn; ghi FPS và tối ưu theo năng lực thiết bị. Với GPU/display khác 60 Hz, ghi frame budget tương ứng, không so FPS thô thiếu ngữ cảnh. Mọi chỉ tiêu đo trên workload đã công bố. CI headless kiểm tra logic và invariant; benchmark GPU thực phải chạy riêng. Không coi 60 FPS trung bình là PASS nếu p99/max cho thấy giật rõ.

Thời gian import, save/load, isolation, NCC, drilling, cutout, G-code generation và render lần đầu: lưu baseline và target cụ thể từng fixture sau profiling; mục tiêu ít nhất không regression đáng kể (đề xuất median không chậm >10% ngoài sai số đo, p95 không xấu >15%) và cải thiện bottleneck đã xác định. Nếu có chi phí bắt buộc vì sửa lỗi correctness, ghi trade-off và nghiệm thu rõ. Thời gian hủy tác vụ phải phản hồi UI ngay; worker dừng ở checkpoint hợp lý, với thuật toán native không ngắt được cần thông báo và chặn stale result.

### 6.4. Các hướng tối ưu cần triển khai sau profiling

| Hạng mục | Yêu cầu kỹ thuật |
|---|---|
| Camera | Pan/zoom chỉ biến đổi view/camera; giữ anchor cursor và độ chính xác world coordinates; không kích hoạt fit-to-view trong mousemove |
| Retained scene | Cache vertex/index buffers, geometry revision, style revision; chỉ invalidation khi nội dung/thực thể thay đổi |
| Render scheduling | Coalesce mousemove/redraw theo refresh budget; latest input wins; không xếp hàng hàng trăm redraw; không dùng debounce dài gây lag |
| Batching | Gộp draw calls theo layer/material/style phù hợp, giữ thứ tự layer/transparency/selection đúng |
| Culling | Spatial index, frustum/viewport query; không rebuild index khi camera đổi; giữ đối tượng ngoài viewport trong model |
| LOD | Display-only simplification/tessellation theo pixel tolerance, chuyển mức có hysteresis; không chỉnh sửa model CAD/IR hoặc G-code chính xác; khi dừng tương tác khôi phục hiển thị cần thiết |
| Picking | R-tree/bounds prefilter, nearest query, hạn chế scan toàn bộ geometry; selection phải chính xác kể cả LOD |
| Grid/HUD | Cache hoặc tính theo viewport nhẹ; cập nhật có giới hạn, không recreate toàn scene vì cursor/ruler |
| VisPy | Tách chuẩn bị mesh khỏi GL upload; update GL resources trên thread sở hữu context; tái sử dụng buffer; kiểm tra pool serialization và `ShapeCollectionVisual` cache |
| Legacy | Tái sử dụng Artists/collections, xem xét blit/draw_idle/viewport transform theo khả năng backend; không clear/re-add toàn axes mỗi pan; đảm bảo fallback vẫn đúng |
| Background jobs | CAM/parser/tessellation nặng chạy nền; UI nhận snapshot immutable; giới hạn update progress/preview; không chờ future hoặc pool.get trên GUI thread |
| Batch load | Fit canvas một lần sau batch; incremental render có budget; đếm pending chính xác; tránh double plot; khi cancel không để pool/cache treo |
| Memory | LRU hoặc budget cache, cleanup project close, giải phóng GPU resource, tránh giữ nhiều deep copy Shapely nếu không cần; profile peak RSS |
| Precision | Geometry canonical giữ precision; nếu GPU float32 gây jitter ở tọa độ lớn, xem xét local origin/rebasing cho render; không đổi tọa độ G-code |

Không mặc định tất cả kỹ thuật trên đều cần; áp dụng dựa trên profiling, ghi lý do, đo trước/sau và bảo toàn chức năng. Không dùng sleep trên GUI thread, `processEvents()` trong vòng lặp nặng như giải pháp chính, vô hiệu hóa selection/grid để che lag, hoặc gọi `QThread.terminate()` như cơ chế cancel thường xuyên.

### 6.5. Kịch bản nghiệm thu hiệu năng bắt buộc

| ID | Kịch bản | Kiểm chứng |
|---|---|---|
| PERF-T01 | Pan ngang/dọc/chéo liên tục, đổi hướng nhanh trên project S/M/L | Frame times, input lag, không giật, không sai camera, không recompute geometry |
| PERF-T02 | Zoom in/out quanh cursor, pan sau zoom, zoom-to-fit | Anchor chính xác, không nhảy hình, không sai bounds |
| PERF-T03 | Pan trên nhiều lớp Gerber/Excellon/CNCJob, grid/HUD bật | Giữ đúng layer, màu, visibility, selection |
| PERF-T04 | Pan/zoom khi Isolation/NCC/Paint/Drill đang chạy | UI vẫn đáp ứng; tác vụ đúng kết quả, không deadlock |
| PERF-T05 | Pan với editor đang hoạt động, hover, snapping, selection | Không mất tương tác hoặc chọn sai hình |
| PERF-T06 | Load project lớn, batch render, đổi project khi worker đang chạy | Progress, cancel, không stale data, fit đúng một lần/batch hợp lệ |
| PERF-T07 | Chạy lại T01–T06 với Matplotlib Legacy | Fallback đúng chức năng, đo riêng |
| PERF-T08 | 100 chu kỳ pan/zoom, 20 chu kỳ open/close; resize/DPI | Không memory/resource leak tăng dần, không crash |
| PERF-T09 | Windows installer thực, GPU driver hỗ trợ và fallback khi OpenGL lỗi | Không crash, không blank canvas, thông báo fallback rõ |
| PERF-T10 | Stress XL, bật/tắt layer lớn, cancel | Không treo, không vượt memory budget đã cấu hình, có đường thoát |

Lưu `benchmarks/` với script chạy tự động, fixture manifest, raw JSON/CSV và report trước/sau. Tạo manual checklist có video/frame capture nếu có môi trường UI thực. Không thay thế đo tương tác bằng benchmark thuật toán thuần.

## 7. Ma trận kiểm thử chức năng bắt buộc

Mỗi chức năng từ inventory phải có ID, test fixture, input, expected output/tolerance, test path, actual result, OS/backend, status PASS/FAIL/BLOCKED, log. Các hàng dưới đây là nhóm tối thiểu, không phải danh sách đầy đủ. Mỗi nhóm cần tách các trường hợp cụ thể; đối chiếu UI/Tcl/API có chung logic.

| Nhóm | Nội dung và tiêu chí |
|---|---|
| Import Gerber | Aperture C/R/O/P/macro theo hỗ trợ, region, polarity, step-repeat, arcs, format/zero suppression, mm/inch, malformed; so bounds, diện tích, topology, số aperture và expected copper |
| Import Excellon | Tool definitions, round/slot, units, zeros, absolute/incremental nếu hỗ trợ, malformed; đúng số lỗ, tọa độ, đường kính, slot geometry |
| Import DXF | LINE/ARC/CIRCLE/POLYLINE/LWPOLYLINE, bulge, SPLINE, INSERT array/rotation/scale, SOLID/TRACE/HATCH theo hỗ trợ; compare geometry/tolerance; nested block và empty data |
| Import SVG | viewBox, unit, transform, rect/rounded rect, path/curve, nested group, scale, malformed; đúng geometry và vị trí |
| PDF/HPGL2/Font/Image | Test mỗi parser/import tool trên format thực, lỗi thông báo đúng; xác định supported subset |
| Geometry | Boolean union/diff/intersection, offset inside/outside, flatten, holes, MultiPolygon, invalid/empty, tolerance, scale/rotate/mirror/skew/translate; topology và units đúng |
| Isolation | Tool radius, passes, overlap, climb/conventional, rest machining, limited area, negative diameter nếu có, narrow clearance; swept area không cắt copper ngoài tolerance |
| NCC/Paint | Các algorithm, overlap, connect/contour, rest, multiple tools, islands/holes; coverage %, residual material, không xâm phạm vùng cấm |
| Drilling | Hole count/positions, per-tool grouping, ordering, peck nếu hỗ trợ, slot-as-drills, toolchange, safe Z, exclusion zones; đúng semantic motion |
| Milling | Phay lỗ/rãnh, đường kính dao nhỏ hơn lỗ, invalid dia, offset, multi-depth; đúng kích thước và đường dao |
| Cutout | Freeform/rect/manual, inside/outside, tool radius, bridges/tabs, mouse bites nếu có, thin board, multipass; giữ cầu nối, đúng board dimension |
| Panelize | Row/column, gap, bounds, mirror/offset, merge, preserve drill/tool IDs; đúng số bản sao, không overlap ngoài cấu hình |
| Double-sided | Mirror axis, reference/origin, alignment holes, top/bottom consistency |
| Rules Check | Trace/clearance/annular ring/hole sizes, fixture có lỗi biết trước và fixture đạt; không báo PASS giả |
| Other tools | Align, calculators, calibration, copper thieving, corners, distances, etch compensation, extract drills, fiducials, film, invert, optimal, PCB wizard, properties, punch, QR, solderpaste, subtraction, transform, PDF/image/shell, tất cả tool mới; mỗi tool phải có test thao tác thật và expected output |
| Editors | Gerber/Excellon/Geometry/Text/G-code: add/remove/select/modify, arrays, buffer, transform, snap, commit/cancel, undo/redo nếu có, export; dữ liệu không sai, UI không treo |
| CNCJob | Single/multi-tool, depth/stepdown, travel, extra cut, order, feeds/spindle, origin, export, parse/preview, plot kind, bounds, multi-pass cuối đúng Z |
| G-code | G0/G1/G2/G3, G90/G91, G20/G21, I/J/R, modal groups, plane/WCS/compensation/canned cycles theo dialect đã cam kết, malformed/unsupported fail rõ |
| Postprocessors | Mỗi profile thực có, header/footer/units/toolchange/laser/probe/dispense, không mất chức năng; semantic test thay vì so text duy nhất |
| Auto-level | Height map import/export, Voronoi/bilinear, sample grid, probe/compensation theo profile, missing points, invalid values; simulator/mock hardware protocol với expected behavior |
| Project | JSON/LZMA, legacy projects, round-trip mọi object/options, duplicate names, missing data, malformed, interrupted load/save, atomic replace, recovery, autosave, no stale tasks |
| Tool database/settings | CRUD, save/load, selection, tool properties, units, preferences, schema migration, invalid inputs, restart persistence |
| Tcl | Liệt kê tất cả registered commands, success/invalid args, error propagation, async timeout, parity UI, script samples; không phá scripting có chủ đích |
| Render/UI | Menu/actions/shortcuts, both backends, layer/color/visibility, pan/zoom, hover, grid, snap, selection, DPI, translation, error dialogs; mục 6 |
| Concurrency | Cancel, repeat task, project switch/close, exception, shutdown, high load, simultaneous tasks, no cross-thread GUI mutation/stale commits |
| Security | Gerber macro math, malicious syntax rejected, input limits, corrupted project, resource exhaustion guards, no arbitrary Python eval in data path |
| Packaging | Clean install/upgrade, launch, load files, CAM workflow, export, locale, native dependencies, uninstall; Windows executable thật |
| Integration | ICAR CNC manifest/G-code contract, simulator, unsupported controller/dialect rejected, unit/coordinate parity; không chạy máy thật tự động |

### 7.1. Golden tests và invariant gia công

- Sử dụng fixture Altium và Proteus có trong repo, cùng synthetic geometry có kích thước và expected result tính độc lập. Không chỉ lấy output baseline làm chân lý; baseline có thể sai.
- Với đường cắt, tính swept area bằng bán kính dao, so với target material, copper/clamp exclusion, board bounds và tolerance đã công bố. Kiểm tra interior holes, narrow channels, tab, residual islands. Kiểm tra depth/stepdown cuối cùng, retract trước rapid XY nếu profile yêu cầu, không rapid qua vùng vật liệu nguy hiểm. Kiểm tra tool identity, spindle/feed, units, origin, no NaN/Inf.
- Với optimizer, kết quả phải là hoán vị hợp lệ của tất cả điểm cần gia công, không mất/trùng lỗ, respects constraints, có start/end đúng. Đo total travel và thời gian; không yêu cầu optimal tuyệt đối nếu heuristic được dùng.
- Với G-code, parse lại bằng interpreter độc lập hoặc expected motion fixture, không chỉ tự kiểm tra bằng cùng implementation có thể cùng sai. So semantic move, modal, arc tolerance và operation boundaries; golden text chỉ là lớp bổ sung.
- Property tests cho transform/inverse, unit conversion round-trip, offsets, empty geometry; fuzz parser trong giới hạn tài nguyên. Không dùng input độc hại trên máy sản xuất.
- Tests có seed cố định, timeout, isolated temp/AppData/QSettings, không ghi đè cấu hình người dùng. Test parallel chỉ khi không share global state.

### 7.2. Những test hiện có cần giữ và nâng cấp

`tools/comprehensive_codebase_audit.py`, `tools/test_logic_fixes.py`, `tools/audit_vi_translation.py`, `tools/test_all_tools_and_editors.py`, `tools/test_cncjob_pipeline.py`, `tools/test_project_load.py`, script/fixture trong `assets/examples` và `excams`.

`test_all_tools_and_editors` chỉ chủ yếu khởi tạo tool/UI và một số parser/project; không được coi là comprehensive functional pass. Sửa fallback WARN/PASS, fixture missing phải fail hoặc skip có lý do rõ, đường dẫn fixture portable, project load chờ completion signal và kiểm tra đúng object count/kind/geometry. `test_cncjob_pipeline` hiện kiểm tra một đoạn G-code ngắn và plot; mở rộng cả chế độ plot, assert một lần render, cut/travel distinction, modal, actual generation. `comprehensive_codebase_audit` phải trả exit code nonzero khi có lỗi bắt buộc.

## 8. Quy trình Git, build và nghiệm thu

Lệnh tham khảo, điều chỉnh theo môi trường và branch hiện tại:

```bash
git status --short
git rev-parse HEAD
git log -1 --oneline
git remote -v
# Nếu working tree clean, HEAD hiện tại là baseline đã có commit.
git switch -c refactor/cam-architecture-phases-1-5
python -m compileall -q appCommon appEditors appGUI appObjects appParsers appTools preprocessors tclCommands tools camlib.py app_Main.py
python tools/comprehensive_codebase_audit.py
python tools/test_logic_fixes.py
python tools/audit_vi_translation.py
python tools/test_all_tools_and_editors.py
python tools/test_cncjob_pipeline.py
python tools/test_project_load.py
# Sau khi tạo tests/ và khai báo pytest dependency:
python -m pytest tests -ra --junitxml=test-results.xml
# Build Windows theo workflow hiện tại và spec đã kiểm tra:
pyinstaller --noconfirm FlatCAM.spec
```

Trên Windows chạy frozen diagnostic `dist\FlatCAM\FlatCAM.exe --check-native-dependencies` theo workflow, kiểm tra exit code/timeout. Dùng Inno Setup `iscc tools/installer.iss` nếu môi trường có compiler. Không coi kích thước bundle là bằng chứng chức năng. Chạy clean installer và thao tác thực với fixture PCB, cả hai backend. Điều chỉnh headless flag theo code thực tế; không giả định `--headless` và `--headless=1` tương đương nếu parser không hỗ trợ.

Commit mẫu theo cụm: `fix(security): replace unsafe numeric evaluation`, `fix(gcode): preserve modal groups and coordinates`, `fix(project): restore atomically and reset autosave`, `fix(render): avoid duplicate CNCJob plot`, `test(ci): enforce regression failures`, `perf(canvas): cache geometry and coalesce camera redraw`, `refactor(cam): extract pure geometry services`, `feat(toolpath): introduce validated motion IR`, `feat(integration): add ICAR CNC interchange`. Commit nhỏ, có test và mô tả; không ghi đè lịch sử. Push nhánh và mở PR khi có quyền; nếu 403, báo lỗi và cung cấp patch/commit local thay vì tuyên bố push thành công.

## 9. Sản phẩm bàn giao và báo cáo kết quả bắt buộc

Tạo/cập nhật trong repository:

| Tệp | Nội dung |
|---|---|
| `docs/SOURCE_CODE_AUDIT.md` | Rà soát toàn repo hiện tại, issue ID, path/line, bằng chứng, status, rủi ro còn lại |
| `docs/FUNCTIONAL_INVENTORY.md` | Danh sách toàn bộ chức năng UI/Tcl/API/tool/editor/parser/postprocessor, test ID và trạng thái |
| `docs/ARCHITECTURE.md` | Kiến trúc thực sau refactor, dependency diagram, lifecycle, threading |
| `docs/IMPLEMENTATION_PROGRESS.md` | Giai đoạn 1–5, issue → commit → test, blocker, quyết định và rollback |
| `docs/TEST_REPORT.md` | Môi trường, lệnh, số test pass/fail/skip/blocked, log, fixtures, test coverage theo chức năng |
| `docs/PERFORMANCE_REPORT.md` | Baseline/after, hardware, workloads, FPS/frame p95/p99/max/input lag/RAM, profiler evidence, backend, biểu đồ nếu có |
| `docs/ICAR_CNC_INTEGRATION.md` | Contract, version, supported dialect, validation, simulator test, giới hạn |
| `docs/BUILD_AND_RELEASE.md` | Dependency lock, build/test/install/upgrade, release version, troubleshooting |
| `tests/`, `benchmarks/` | Test và benchmark có thể tái chạy, fixtures, raw results, scripts |
| `CHANGELOG.md` | Thay đổi chức năng, sửa lỗi, tương thích, migration, breaking changes nếu được duyệt |

Mẫu ghi nhận một testcase:

```text
ID: PERF-T01-M-VISPY
Commit: <SHA>
Environment: <Windows, GPU/driver, refresh, Python/Qt versions>
Fixture: <path/hash/vertices/layers>
Command / replay: <exact command>
Expected: <threshold and correctness invariants>
Actual: <median FPS, frame p95/p99/max, input latency, geometry recompute count>
Status: PASS | FAIL | BLOCKED
Evidence: <log/raw JSON/video path>
```

Mẫu báo cáo cuối mỗi giai đoạn: baseline SHA, HEAD SHA, changed files, issue IDs resolved/open, tests executed with exit code, performance before/after, regression risk, compatibility notes, next gate. Mọi giả định và quyết định chưa được chủ dự án chỉ định phải ghi rõ. Không dùng số lượng test pass để thay thế test coverage theo chức năng.

## 10. Definition of Done — tiêu chí hoàn thành toàn dự án

- [ ] Đã đọc và kiểm kê toàn bộ mã nguồn hiện tại, kể cả các module không nằm trong audit ban đầu; mọi issue có trạng thái và bằng chứng.
- [ ] Hoàn thành giai đoạn 1–5 bằng mã nguồn hoạt động thực, không chỉ skeleton/doc.
- [ ] Toàn bộ chức năng hiện có được bảo toàn và có test chức năng, kết quả mong đợi, test ID; mọi hạn chế hỗ trợ được mô tả rõ.
- [ ] Không có P0/P1 tồn đọng mà không được chủ dự án chấp thuận rõ; không báo success giả.
- [ ] Pan/zoom đạt tiêu chí trên máy tham chiếu cho workload đã công bố, cả VisPy và Legacy theo phạm vi nghiệm thu; không tái tính CAM khi pan, không giật/đơ UI khi worker chạy.
- [ ] Đã đo FPS, p95/p99/max frame time, input lag, event-loop responsiveness, RAM, project/CAM timing trước và sau; có raw evidence.
- [ ] G-code đúng semantic cho dialect hỗ trợ; validator/preview/export nhất quán; fixture kiểm chứng kích thước và đường dao, không làm mất chức năng postprocessor.
- [ ] Save/load transaction, autosave, backward compatibility, cancellation, shutdown và security regression pass.
- [ ] Pure CAM core chạy headless không cần Qt; API/adapter legacy hoạt động; không có dependency đảo ngược không cần thiết.
- [ ] Tất cả test được thực thi thật trong môi trường phù hợp, lỗi làm CI fail, skips/blockers minh bạch; không có false PASS.
- [ ] Windows installer build/launch và workflow PCB thật qua fixture pass, native dependencies hoạt động, locale/UI được kiểm tra.
- [ ] Integration ICAR CNC được xác minh bằng contract/simulator trong phạm vi quyền và capability; nếu chưa có quyền repo thứ hai, ghi blocker và không giả định đã hoàn tất.
- [ ] Commit/push/PR xác minh được SHA; docs và test/perf reports đầy đủ; không force push, không ghi đè thay đổi của user.

**Chỉ tuyên bố hoàn thành sau khi checklist và bằng chứng nghiệm thu đạt. Nếu một tiêu chí chưa thể kiểm thử, phải giữ trạng thái chưa hoàn thành hoặc BLOCKED; không gộp chung thành PASS.**

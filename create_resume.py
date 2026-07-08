"""
create_resume.py - 生成李小腾腾讯校招专属简历
"""
from docx import Document
from docx.shared import Pt, Cm, RGBColor, Inches
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml.ns import qn
from docx.oxml import OxmlElement
import copy


# ============================================================
# 辅助函数（QA区块渲染器）
# ============================================================
def qa_section(doc, question, answers):
    p_q = doc.add_paragraph()
    p_q.paragraph_format.left_indent = Cm(0.3)
    p_q.paragraph_format.space_before = Pt(10)
    p_q.paragraph_format.space_after = Pt(3)
    r_q = p_q.add_run(question)
    set_run_font(r_q, size=10.5, bold=True, color=(30, 30, 30))

    for item in answers:
        if isinstance(item, tuple):
            main = item[0]
            sub = item[1] if len(item) > 1 else None
        else:
            main = item
            sub = None
        p_a = doc.add_paragraph()
        p_a.paragraph_format.left_indent = Cm(0.8)
        p_a.paragraph_format.space_before = Pt(1)
        p_a.paragraph_format.space_after = Pt(1)
        r_a = p_a.add_run(main)
        set_run_font(r_a, size=10)
        if sub:
            r_s = p_a.add_run(sub)
            set_run_font(r_s, size=10, color=(100, 100, 100))


doc = Document()

# --- 页面设置 ---
section = doc.sections[0]
section.page_width = Cm(21)
section.page_height = Cm(29.7)
section.left_margin = Cm(2.5)
section.right_margin = Cm(2.5)
section.top_margin = Cm(2)
section.bottom_margin = Cm(2)

# --- 字体设置函数 ---
def set_run_font(run, name='微软雅黑', size=11, bold=False, color=None):
    run.font.name = name
    run._element.rPr.rFonts.set(qn('w:eastAsia'), name)
    run.font.size = Pt(size)
    run.font.bold = bold
    if color:
        run.font.color.rgb = RGBColor(*color)

def heading_para(doc, text, level=1):
    """自定义标题段落"""
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(14 if level == 1 else 8)
    p.paragraph_format.space_after = Pt(4)
    run = p.add_run(text)
    if level == 1:
        set_run_font(run, size=14, bold=True, color=(26, 79, 138))
        # 下划线装饰
        pPr = p._element.get_or_add_pPr()
        pBdr = OxmlElement('w:pBdr')
        bottom = OxmlElement('w:bottom')
        bottom.set(qn('w:val'), 'single')
        bottom.set(qn('w:sz'), '6')
        bottom.set(qn('w:space'), '1')
        bottom.set(qn('w:color'), '1A4F8A')
        pBdr.append(bottom)
        pPr.append(pBdr)
    else:
        set_run_font(run, size=11, bold=True, color=(50, 50, 50))
    return p

def normal_para(doc, text='', bold_parts=None, indent=False):
    """普通段落，bold_parts为[(start, end, bold), ...]"""
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(2)
    p.paragraph_format.space_after = Pt(2)
    if indent:
        p.paragraph_format.left_indent = Cm(0.5)
    if text:
        run = p.add_run(text)
        set_run_font(run, size=10.5)
    return p

def bullet_para(doc, text, indent=0.5):
    """项目符号段落"""
    p = doc.add_paragraph(style='List Bullet')
    p.paragraph_format.left_indent = Cm(indent)
    p.paragraph_format.space_before = Pt(1)
    p.paragraph_format.space_after = Pt(1)
    run = p.add_run(text)
    set_run_font(run, size=10.5)
    return p

def mixed_para(doc, parts, indent=0.5):
    """混合样式段落 parts=[('text', bold, color_tuple_or_None), ...]"""
    p = doc.add_paragraph()
    p.paragraph_format.left_indent = Cm(indent)
    p.paragraph_format.space_before = Pt(1)
    p.paragraph_format.space_after = Pt(1)
    for text, bold, color in parts:
        run = p.add_run(text)
        set_run_font(run, size=10.5, bold=bold, color=color)
    return p

def add_divider(doc, color='1A4F8A'):
    """添加分隔线"""
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(4)
    p.paragraph_format.space_after = Pt(4)
    pPr = p._element.get_or_add_pPr()
    pBdr = OxmlElement('w:pBdr')
    bottom = OxmlElement('w:bottom')
    bottom.set(qn('w:val'), 'single')
    bottom.set(qn('w:sz'), '4')
    bottom.set(qn('w:space'), '1')
    bottom.set(qn('w:color'), color)
    pBdr.append(bottom)
    pPr.append(pBdr)
    return p

# ============================================================
# 页面1：简历主体
# ============================================================

# --- 姓名标题 ---
p_name = doc.add_paragraph()
p_name.alignment = WD_ALIGN_PARAGRAPH.CENTER
p_name.paragraph_format.space_before = Pt(0)
p_name.paragraph_format.space_after = Pt(6)
run_name = p_name.add_run('李小腾')
set_run_font(run_name, size=22, bold=True, color=(26, 79, 138))

# --- 联系信息行 ---
p_info = doc.add_paragraph()
p_info.alignment = WD_ALIGN_PARAGRAPH.CENTER
p_info.paragraph_format.space_before = Pt(0)
p_info.paragraph_format.space_after = Pt(12)
info_parts = [
    ('电话: 188-****-8888    ', False, None),
    ('|    ', False, (150, 150, 150)),
    ('邮箱: liteng@example.com    ', False, None),
    ('|    ', False, (150, 150, 150)),
    ('求职: 腾讯·软件开发-后台开发', True, (220, 50, 50)),
]
for text, bold, color in info_parts:
    r = p_info.add_run(text)
    set_run_font(r, size=10, bold=bold, color=color)

add_divider(doc)

# ============================================================
# 一、教育背景
# ============================================================
heading_para(doc, '一、教育背景')

p_edu = doc.add_paragraph()
p_edu.paragraph_format.left_indent = Cm(0.5)
p_edu.paragraph_format.space_before = Pt(4)
p_edu.paragraph_format.space_after = Pt(2)
r1 = p_edu.add_run('河北农业大学')
set_run_font(r1, size=11, bold=True)
r2 = p_edu.add_run('　　物联网工程专业　　本科　　2022 - 2026届')
set_run_font(r2, size=10.5)
p_edu2 = doc.add_paragraph()
p_edu2.paragraph_format.left_indent = Cm(0.5)
p_edu2.paragraph_format.space_before = Pt(1)
p_edu2.paragraph_format.space_after = Pt(4)
r3 = p_edu2.add_run('GPA: 3.2/4.0　｜　主修课程：数据结构、计算机网络、操作系统、数据库系统、嵌入式开发')
set_run_font(r3, size=10)

# ============================================================
# 二、专业技能
# ============================================================
heading_para(doc, '二、专业技能')

skills = [
    ('编程语言', 'Python（主力）、C/C++、Shell、SQL'),
    ('Web框架', 'FastAPI（生产级项目）、Flask'),
    ('数据库', 'MySQL（主从复制、索引优化）、SQLite'),
    ('缓存/中间件', 'Redis（TTL键值存储、fakeredis降级方案）、WebSocket'),
    ('开发工具', 'Git、GitHub、Linux命令行、PyCharm'),
    ('其他', 'HTTP REST API、JWT Token认证、设计模式、SQLAlchemy ORM'),
]
for cat, desc in skills:
    mixed_para(doc, [
        (f'【{cat}】', True, (26, 79, 138)),
        (f'  {desc}', False, None),
    ], indent=0.5)

# ============================================================
# 三、项目经验
# ============================================================
heading_para(doc, '三、项目经验')

# ---------- 项目1 ----------
p_proj1_title = doc.add_paragraph()
p_proj1_title.paragraph_format.left_indent = Cm(0.5)
p_proj1_title.paragraph_format.space_before = Pt(6)
p_proj1_title.paragraph_format.space_after = Pt(2)
r_title = p_proj1_title.add_run('项目一：IoT 设备状态上报与告警管理后台')
set_run_font(r_title, size=11, bold=True)
r_sub = p_proj1_title.add_run('　　Python + FastAPI + MySQL + Redis + WebSocket　　2026年6月 - 7月（个人项目，面试时重点阐述）')
set_run_font(r_sub, size=9.5, color=(100, 100, 100))

proj1_bullets = [
    '项目背景：模拟物联网设备（传感器/控制器）的状态数据上报与实时告警，为工业互联网场景提供后台支撑。',
    '核心架构：设备(模拟器) → FastAPI REST API → MySQL持久化 + Redis缓存 → WebSocket实时推送 → Web管理后台。',
    '告警引擎：实现了完整的阈值告警规则引擎（P0-P3四级），支持 > < >= <= == != 六种比较操作符。',
    'Redis冷却机制：用 Redis SETEX 实现告警冷却时间（默认300秒），防止告警风暴（Alert Storm），同一规则冷却期内不重复告警。',
    'JWT 无状态认证：设备注册后下发 JWT Token，Token 包含设备身份与过期时间，服务端无 Session 存储，支持水平扩展。',
    'WebSocket 实时推送：管理后台通过 WebSocket 长连接实时接收告警推送，延迟从轮询的5秒降至毫秒级。',
    '线程安全的广播设计：在同步路由线程中使用独立 Daemon Thread + 独立事件循环向 WebSocket 广播，零阻塞。',
    '技术亮点：策略模式实现告警比较、Redis TTL 防重复告警、WebSocket 替代轮询、JWT 无状态认证。',
]
for b in proj1_bullets:
    bullet_para(doc, b)

# ---------- 项目2 ----------
p_proj2_title = doc.add_paragraph()
p_proj2_title.paragraph_format.left_indent = Cm(0.5)
p_proj2_title.paragraph_format.space_before = Pt(8)
p_proj2_title.paragraph_format.space_after = Pt(2)
r2_title = p_proj2_title.add_run('项目二：device_simulator 设备模拟器（配套工具）')
set_run_font(r2_title, size=11, bold=True)
r2_sub = p_proj2_title.add_run('　　Python + httpx + asyncio　　随主项目交付')
set_run_font(r2_sub, size=9.5, color=(100, 100, 100))

proj2_bullets = [
    '模拟真实设备行为：按配置周期（默认60秒）自动上报温度/湿度/电压等指标，并随机注入异常值触发告警。',
    '多设备并发模拟：支持配置多个模拟设备，同时向 API 发送请求，测试告警引擎的并发处理能力。',
    '自动心跳保活：每个设备独立发送心跳，维持 Redis TTL 在线状态，模拟真实设备接入网络后的行为。',
    '验证系统完整性：无需真实硬件，即可完整验证告警触发、冷却生效、WebSocket推送的端到端流程。',
]
for b in proj2_bullets:
    bullet_para(doc, b)

# ============================================================
# 四、自我评价
# ============================================================
heading_para(doc, '四、自我评价')

self_eval = [
    '对后台开发有强烈热情，习惯动手实践来理解技术原理，项目全程自主实现，非简单复制粘贴。',
    '学习能力强：2026年6月从零学习 FastAPI + MySQL + Redis，2周内完成项目从设计到上线的全流程。',
    '编码规范意识：使用 Pydantic 进行严格数据校验、SQLAlchemy ORM 防注入、统一异常处理、完整接口文档。',
    '理解工程思维：在没有 Redis 真机环境的约束下，设计了 fakeredis 降级方案，体现了问题解决能力。',
    '求职定位清晰：目标腾讯后台开发岗，能正视自己"无实习经验"的短板，但项目积累扎实，面试可证明实力。',
]
for i, b in enumerate(self_eval):
    mixed_para(doc, [(f'{i+1}. ', True, (26, 79, 138)), (b, False, None)], indent=0.5)

# ============================================================
# 分隔页
# ============================================================
doc.add_page_break()

# ============================================================
# 页面2：面试重点问答
# ============================================================

p_part2_title = doc.add_paragraph()
p_part2_title.alignment = WD_ALIGN_PARAGRAPH.CENTER
p_part2_title.paragraph_format.space_before = Pt(0)
p_part2_title.paragraph_format.space_after = Pt(12)
r_t = p_part2_title.add_run('【面试重点问答】腾讯后台开发·备考手册')
set_run_font(r_t, size=16, bold=True, color=(26, 79, 138))

p_tip = doc.add_paragraph()
p_tip.alignment = WD_ALIGN_PARAGRAPH.CENTER
p_tip.paragraph_format.space_before = Pt(0)
p_tip.paragraph_format.space_after = Pt(16)
r_tip = p_tip.add_run('以下问题均基于项目实际经历，面试时可自然引用，而非背答案')
set_run_font(r_tip, size=10, color=(150, 50, 50))

add_divider(doc, 'CC0000')

# ---- 通用基础类 ----
heading_para(doc, '一、计网/操作系统基础（必问）')

qa_section(doc, 'Q1: JWT 的缺点是什么？如何弥补？', [
    ('缺点1：无状态导致无法主动失效。Token 发放后服务端无记录，过期前无法撤销。',
     '→ 解决：短期 Token（项目设720小时）+ 黑名单存入 Redis（项目未实现生产级，可提及）。'),
    ('缺点2：Token 体积大，每次请求都带，浪费带宽。',
     '→ 解决：只存必要信息（device_code, device_type），不存权限等冗余数据。'),
    ('优点：无服务端 Session 存储，支持分布式集群水平扩展，这是我们选择 JWT 的主要原因。'),
])

qa_section(doc, 'Q2: Redis 过期 key 的删除策略是什么？', [
    ('惰性删除（Lazy Expiration）：key 被访问时检查是否过期，过期则删除。优点：节省 CPU；缺点：过期 key 长时间不被访问会占用内存。'),
    ('定期删除（Active Expiration）：Redis 每隔一段时间随机抽取设置了过期时间的 key 检查，删除其中过期的。频率可通过 hz 配置。'),
    ('我们项目用 SETEX 设置告警冷却时间，就是利用了 Redis TTL 自动过期的特性，不需要额外清理线程。'),
])

qa_section(doc, 'Q3: TCP 和 UDP 的区别？如何选型？', [
    ('TCP：面向连接、可靠传输、有流量控制/拥塞控制，适用于数据必须完整到达的场景（HTTP、邮件）。'),
    ('UDP：无连接、不保证可靠传输，延迟低，适用于实时性要求高、可容忍少量丢包的场景（视频流、游戏、VoIP）。'),
    ('我们项目设备状态上报用 HTTP/TCP 保证可靠性；告警推送用 WebSocket（基于TCP的长连接），心跳也用 TCP。'),
])

qa_section(doc, 'Q4: HTTP 和 WebSocket 的区别？长连接的优势？', [
    ('HTTP 是请求-响应模型，服务端不能主动推送，客户端只能轮询（浪费资源，延迟高）。'),
    ('WebSocket 是全双工长连接，建立后服务端可以随时主动向客户端发消息。'),
    ('我们用 WebSocket 实现告警实时推送，客户端打开页面后自动建立连接，告警触发后毫秒级到达；对比轮询方案（每5秒请求一次），服务器压力降低90%以上。'),
])

# ---- 数据库类 ----
heading_para(doc, '二、数据库相关（高频追问）')

qa_section(doc, 'Q5: SQLAlchemy 的 Session 生命周期是怎样的？', [
    ('Session 是数据库会话，代表了一次数据库操作的事务上下文。我们每个 API 请求创建一个 Session（通过 Depends get_db），请求结束后 commit 并关闭。'),
    ('项目中使用 db.commit() 后 Session 过期，下次访问模型属性需要刷新（db.refresh）；这是 ORM 防止脏读的安全机制。'),
    ('核心原则：一个请求一个 Session，请求结束必须关闭，防止连接泄漏。'),
])

qa_section(doc, 'Q6: MySQL 索引什么时候失效？如何优化？', [
    ('失效场景：使用函数（WHERE YEAR(created_at)）、隐式类型转换（字符串字段用数字查）、最左前缀中断（联合索引不遵循顺序）。'),
    ('优化方向：覆盖索引（查询字段全在索引中，无需回表）、EXPLAIN 分析执行计划、避免 SELECT *。'),
    ('我们项目的 alert_rules 表对 device_code、is_enabled 建了索引，查询时走索引而非全表扫描。'),
])

qa_section(doc, 'Q7: Redis 适合存什么数据？有哪些数据结构？', [
    ('适合：频繁读写、过期删除、会话缓存、计数器、消息队列、分布式锁。'),
    ('数据结构：String、Hash、List、Set、ZSet（有序集合）、Bitmaps、HyperLogLog。'),
    ('我们用 String 结构的 SETEX 做告警冷却（key=alert:cooldown:{rule_id}:{device_code}），TTL 300秒后自动删除，不需要额外清理逻辑。'),
])

# ---- FastAPI/框架类 ----
heading_para(doc, '三、FastAPI / Web 框架（高频追问）')

qa_section(doc, 'Q8: FastAPI 和 Flask 的核心区别是什么？', [
    ('Flask：同步框架，默认单线程，请求在主线程处理，适合 IO 密集型简单项目。'),
    ('FastAPI：基于 Starlette + async/await 原生异步，请求可异步处理，吞吐率远高于 Flask。'),
    ('FastAPI 自动生成 OpenAPI 文档（Pydantic 类型推导），我们项目的 /docs 就是自动生成的，调试 API 非常方便。'),
    ('FastAPI 支持依赖注入（Depends），数据库 Session、认证等逻辑解耦得非常好。'),
])

qa_section(doc, 'Q9: 同步路由和异步路由的区别？什么时候用 async def？', [
    ('同步路由（def）：在同步线程池中执行，适合 CPU 密集型或调用阻塞 IO 的场景。'),
    ('异步路由（async def）：在事件循环中执行，适合异步 IO 操作（数据库异步驱动、HTTP 异步客户端）。'),
    ('我们的路由都用 def，因为 SQLAlchemy 目前使用的是同步驱动，所以用线程池处理，不阻塞事件循环。'),
    ('如果用 async 路由 调用同步代码，会阻塞整个事件循环导致并发能力大幅下降——这是实战中容易踩的坑。'),
])

# ---- 项目设计类 ----
heading_para(doc, '四、项目设计类（决定录用关键）')

qa_section(doc, 'Q10: 告警冷却机制是怎么设计的？为什么用 Redis？', [
    ('设计：用 Redis SETEX key=alert:cooldown:{rule_id}:{device_code}，TTL=cooldown_seconds，下次触发前先检查 key 是否存在，存在则跳过。'),
    ('为什么用 Redis：Redis 的 SETEX 是原子操作，SET + EXPIRE 合一，不存在并发竞争；TTL 自动过期，无需定时清理线程。'),
    ('为什么不用 MySQL：MySQL 写入开销大，频繁DELETE会锁表；Redis 是内存数据库，读写性能高两个数量级。'),
    ('降级方案：如果 Redis 服务不可用，系统降级使用 fakeredis（内存模拟），告警功能继续工作，只是失去了分布式共享冷却的能力——这是工程上常用的容错思维。'),
])

qa_section(doc, 'Q11: WebSocket 在同步路由里如何实现广播？遇到过什么问题？', [
    ('问题：WebSocket 的 broadcast() 是协程，不能在同步路由中直接 await；尝试 anyio.from_thread.run() 也失败了，因为 FastAPI 同步路由线程不在 AnyIO worker 上下文中。'),
    ('解决：创建独立 Daemon Thread，在线程内新建事件循环来执行 broadcast()。这样彻底隔离，不依赖主线程的事件循环，也不会阻塞 API 请求。'),
    ('面试加分点：知道 Thread 和 async/await 的边界，理解事件循环的线程亲缘性，这是区分"会用框架"和"理解原理"的标志。'),
])

qa_section(doc, 'Q12: 如果10万台设备同时上报数据，系统如何应对？', [
    ('应用层：FastAPI + Uvicorn 多 Worker（nginx 反向代理 + 负载均衡），每个 Worker 处理部分设备请求。'),
    ('数据库层：MySQL 连接池（SQLAlchemy Pool），限制最大连接数；写告警记录可批量 INSERT，减少 commit 次数。'),
    ('Redis 层：告警冷却全部在 Redis 内存中处理，不走数据库，高并发下优势明显。'),
    ('消息队列（未来扩展）：引入 Kafka/RabbitMQ 缓冲上报请求，告警引擎作为 Consumer 异步消费，实现生产端和消费端解耦。'),
    ('这个项目目前是单机版，但设计时考虑了扩展方向，面试时可以主动提及：下一步会引入 MQ。'),
])

qa_section(doc, 'Q13: 项目中有哪些设计模式？', [
    ('策略模式：告警比较操作符（> < >= <= == !=）映射到 Python operator 模块的函数对象，动态调用，新增操作符不需要改原有代码，只加一个映射即可。'),
    ('依赖注入：FastAPI 的 Depends() 机制，get_db 注入 Session、Header 注入认证信息，逻辑清晰、易测试。'),
    ('工厂模式：AlertEngine 类负责创建 AlertRecord 对象实例，将告警等级标签映射到文字，与数据库模型解耦。'),
])

# ---- 算法/场景类 ----
heading_para(doc, '五、手撕算法 / 场景设计')

qa_section(doc, 'Q14: 10亿个整数中找第10000大的数（Top-K 问题）', [
    ('解法1：堆排序。维护大小为10000的小顶堆，遍历所有数，比堆顶大就替换。复杂度 O(N log K)，空间 O(K)。'),
    ('解法2：快速选择（QuickSelect）。类似快速排序的切分，递归找第 K 大，平均 O(N)。'),
    ('工业实现：Python 的 heapq.nlargest(K, data)，底层就是堆。面试手撕推荐堆解法，思路清晰，代码简洁。'),
])

qa_section(doc, 'Q15: 设计一个短链系统（发号器策略）', [
    ('发号器策略：用分布式 ID 生成器（雪花算法）给每个 URL 发一个递增整数，转为62进制（a-zA-Z0-9）生成6位短码。'),
    ('存储：短码 → 长URL 存在 Redis（热数据）+ MySQL（持久化）。'),
    ('唯一性：分布式 ID 保证多节点不冲突，Redis SET NX 保证短码不重复写入。'),
    ('缺点：ID 连续，有安全隐患（可通过加盐或哈希打乱）。'),
    ('替代方案：哈希策略，对长 URL 做 MD5/SHA256，取前6位查重，有冲突加随机后缀。'),
])

qa_section(doc, 'Q16: Redis 分布式锁的实现与注意事项', [
    ('基础实现：SET key value NX EX timeout（原子设置 + 过期时间）。释放锁时用 Lua 脚本验证 value 是否是自己的，防止误删他人锁。'),
    ('注意事项：必须设置过期时间（防止进程崩溃后锁无法释放）；值要唯一（防止释放他人锁）；建议 Redisson 封装好的实现。'),
    ('我们项目的告警冷却用的 SETEX，但那是"状态记录"而非"锁"，场景不同：冷却是 TTL 自动删除，不需要主动释放。'),
])

# ---- 面试技巧 ----
heading_para(doc, '六、面试加分技巧')

tips = [
    ('主动暴露技术难点：', '在讲项目时，主动说"这个项目有个技术难点我当时卡住了..."，然后讲解决方案。这比等面试官追问好十倍。'),
    ('用数字量化成果：', '"支持10万台设备"比"支持大量设备"有说服力得多。量化你的系统规模、优化的性能指标。'),
    ('承认不足但展示学习能力：', '"我没有实习经验，但为了准备这个项目，我系统学习了 FastAPI、MySQL 优化、Redis 缓存策略..."'),
    ('反向提问环节：', '可以问"团队的技术栈是什么？新人培养机制？"展现你对岗位的认真程度。'),
    ('项目要能自圆其说：', '面试官可能问"为什么用 Redis 而不是 MySQL？"、"为什么用 FastAPI 而不是 Flask？"，每个选择要有理由。'),
]
for title, content in tips:
    mixed_para(doc, [(f'  {title}', True, (180, 50, 50)), (content, False, None)], indent=0.5)

# ============================================================
# 保存
# ============================================================
output_path = r'D:\my_project\iot-alert-system\腾讯校招简历_李小腾.docx'
doc.save(output_path)
print(f'简历已生成: {output_path}')

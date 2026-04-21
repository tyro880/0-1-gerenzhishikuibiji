import re
from app import create_app
from models import db, Folder, Note, Link, Tag, note_tags

def extract_links(content):
    pattern = r'\[\[([^\]]+)\]\]'
    return re.findall(pattern, content)

def clear_all_data():
    print("正在清空旧数据...")
    
    Link.query.delete()
    db.session.execute(note_tags.delete())
    Note.query.delete()
    Tag.query.delete()
    
    subfolders = Folder.query.filter(Folder.parent_id != None).all()
    for f in subfolders:
        db.session.delete(f)
    db.session.commit()
    
    root_folders = Folder.query.all()
    for f in root_folders:
        db.session.delete(f)
    db.session.commit()
    
    print("旧数据已清空！")

def init_data():
    app = create_app()
    
    with app.app_context():
        clear_all_data()
        
        print("正在创建示例数据...")
        
        folder1 = Folder(name='编程开发')
        folder2 = Folder(name='数据库')
        folder3 = Folder(name='算法')
        db.session.add_all([folder1, folder2, folder3])
        db.session.flush()
        
        folder1_1 = Folder(name='Python', parent_id=folder1.id)
        folder1_2 = Folder(name='JavaScript', parent_id=folder1.id)
        folder2_1 = Folder(name='SQLite', parent_id=folder2.id)
        db.session.add_all([folder1_1, folder1_2, folder2_1])
        db.session.flush()
        
        note1 = Note(
            title='Python基础语法',
            content='# Python基础语法\n\n## 变量类型\n\nPython 支持多种变量类型：\n\n```python\nx = 10          # 整数\ny = 3.14        # 浮点数\nname = "张三"    # 字符串\nis_student = True  # 布尔值\n```\n\n## 列表和字典\n\n```python\n# 列表\nfruits = ["苹果", "香蕉", "橙子"]\nfor fruit in fruits:\n    print(fruit)\n\n# 字典\nperson = {"name": "张三", "age": 25}\nprint(person["name"])\n```\n\n相关内容请参考 [[Python进阶技巧]] 和 [[Python数据结构]]。',
            folder_id=folder1_1.id
        )
        
        note2 = Note(
            title='Python进阶技巧',
            content='# Python进阶技巧\n\n## 列表推导式\n\n```python\n# 创建平方列表\nsquares = [x**2 for x in range(10)]\nprint(squares)  # [0, 1, 4, 9, 16, 25, 36, 49, 64, 81]\n\n# 带条件的推导式\neven_squares = [x**2 for x in range(10) if x % 2 == 0]\n```\n\n## 生成器表达式\n\n生成器表达式使用圆括号，它是惰性求值的：\n\n```python\ngen = (x**2 for x in range(1000000))\nfor num in gen:\n    if num > 100:\n        break\n    print(num)\n```\n\n参考链接：[[Python基础语法]]、[[Python数据结构]]、[[JavaScript异步编程]]',
            folder_id=folder1_1.id
        )
        
        note3 = Note(
            title='Python数据结构',
            content='# Python数据结构\n\n## 常用数据结构\n\n### 1. 列表 (List)\n有序可变序列，支持索引访问。\n\n### 2. 元组 (Tuple)\n有序不可变序列，性能更好。\n\n### 3. 集合 (Set)\n无序不重复元素集合。\n\n```python\nmy_set = {1, 2, 3, 3}\nprint(my_set)  # {1, 2, 3}\n```\n\n### 4. 字典 (Dict)\n键值对映射结构。\n\n## 选择合适的数据结构\n\n根据具体需求选择：\n- 需要索引访问用列表\n- 需要去重用集合\n- 需要键值对用字典\n\n相关笔记：[[Python基础语法]]、[[算法基础]]、[[排序算法]]',
            folder_id=folder1_1.id
        )
        
        note4 = Note(
            title='JavaScript异步编程',
            content='# JavaScript异步编程\n\n## Promise\n\nPromise 是处理异步操作的方式：\n\n```javascript\nconst promise = new Promise((resolve, reject) => {\n    setTimeout(() => {\n        resolve("操作成功");\n    }, 1000);\n});\n\npromise.then(result => {\n    console.log(result);\n}).catch(error => {\n    console.error(error);\n});\n```\n\n## async/await\n\nES2017 引入的语法糖，让异步代码看起来像同步：\n\n```javascript\nasync function fetchData() {\n    try {\n        const response = await fetch("/api/data");\n        const data = await response.json();\n        return data;\n    } catch (error) {\n        console.error("获取数据失败:", error);\n    }\n}\n```\n\n参考：[[Python进阶技巧]]、[[数据库查询优化]]',
            folder_id=folder1_2.id
        )
        
        note5 = Note(
            title='SQLite基础教程',
            content='# SQLite基础教程\n\n## 什么是 SQLite\n\nSQLite 是一个轻量级的嵌入式数据库，不需要服务器进程。\n\n## 创建数据库\n\n```sql\n-- 连接或创建数据库\nsqlite3 mydatabase.db\n\n-- 创建表\nCREATE TABLE users (\n    id INTEGER PRIMARY KEY AUTOINCREMENT,\n    name TEXT NOT NULL,\n    email TEXT UNIQUE,\n    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP\n);\n```\n\n## 基本查询\n\n```sql\n-- 插入数据\nINSERT INTO users (name, email) VALUES ("张三", "zhangsan@example.com");\n\n-- 查询数据\nSELECT * FROM users;\nSELECT name, email FROM users WHERE id = 1;\n\n-- 更新数据\nUPDATE users SET email = "new@example.com" WHERE id = 1;\n\n-- 删除数据\nDELETE FROM users WHERE id = 1;\n```\n\n相关内容：[[数据库查询优化]]',
            folder_id=folder2_1.id
        )
        
        note6 = Note(
            title='数据库查询优化',
            content='# 数据库查询优化\n\n## 索引优化\n\n索引是提高查询性能的关键：\n\n```sql\n-- 创建索引\nCREATE INDEX idx_users_name ON users(name);\nCREATE INDEX idx_users_email ON users(email);\n\n-- 复合索引\nCREATE INDEX idx_orders_user_date ON orders(user_id, order_date);\n```\n\n## 查询优化技巧\n\n1. **避免 SELECT ***：只查询需要的列\n2. **使用 LIMIT**：限制返回的行数\n3. **EXPLAIN 分析**：查看查询执行计划\n4. **避免在 WHERE 中使用函数**：会导致索引失效\n\n## 示例\n\n```sql\n-- 不好的写法\nSELECT * FROM users WHERE YEAR(created_at) = 2024;\n\n-- 好的写法\nSELECT id, name FROM users WHERE created_at >= "2024-01-01" AND created_at < "2025-01-01";\n```\n\n参考笔记：[[SQLite基础教程]]、[[JavaScript异步编程]]',
            folder_id=folder2_1.id
        )
        
        note7 = Note(
            title='算法基础',
            content='# 算法基础\n\n## 什么是算法\n\n算法是解决问题的一系列步骤。好的算法应该是：\n- 正确的\n- 高效的（时间复杂度低）\n- 节省空间的（空间复杂度低）\n\n## 时间复杂度\n\n常见的时间复杂度：\n- O(1)：常数时间\n- O(log n)：对数时间\n- O(n)：线性时间\n- O(n log n)：线性对数时间\n- O(n²)：平方时间\n\n## 空间复杂度\n\n算法执行过程中需要的额外存储空间。\n\n相关：[[排序算法]]、[[Python数据结构]]',
            folder_id=folder3.id
        )
        
        note8 = Note(
            title='排序算法',
            content='# 排序算法\n\n## 冒泡排序\n\n最简单的排序算法：\n\n```python\ndef bubble_sort(arr):\n    n = len(arr)\n    for i in range(n):\n        for j in range(0, n - i - 1):\n            if arr[j] > arr[j + 1]:\n                arr[j], arr[j + 1] = arr[j + 1], arr[j]\n    return arr\n```\n\n时间复杂度：O(n²)\n\n## 快速排序\n\n基于分治思想的高效算法：\n\n```python\ndef quick_sort(arr):\n    if len(arr) <= 1:\n        return arr\n    pivot = arr[len(arr) // 2]\n    left = [x for x in arr if x < pivot]\n    middle = [x for x in arr if x == pivot]\n    right = [x for x in arr if x > pivot]\n    return quick_sort(left) + middle + quick_sort(right)\n```\n\n时间复杂度：平均 O(n log n)，最坏 O(n²)\n\n参考：[[算法基础]]、[[Python基础语法]]',
            folder_id=folder3.id
        )
        
        notes = [note1, note2, note3, note4, note5, note6, note7, note8]
        db.session.add_all(notes)
        db.session.flush()
        
        title_to_id = {n.title: n.id for n in notes}
        
        for note in notes:
            linked_titles = extract_links(note.content)
            for title in linked_titles:
                if title in title_to_id and title_to_id[title] != note.id:
                    existing = Link.query.filter_by(
                        source_id=note.id,
                        target_id=title_to_id[title]
                    ).first()
                    if not existing:
                        link = Link(source_id=note.id, target_id=title_to_id[title])
                        db.session.add(link)
        
        db.session.commit()
        
        print("=" * 50)
        print("示例数据创建完成！")
        print("=" * 50)
        print("\n文件夹结构：")
        print("├── 编程开发")
        print("│   ├── Python (3篇笔记)")
        print("│   └── JavaScript (1篇笔记)")
        print("├── 数据库")
        print("│   └── SQLite (2篇笔记)")
        print("└── 算法 (2篇笔记)")
        
        print(f"\n笔记列表（共{len(notes)}条）：")
        for i, note in enumerate(notes, 1):
            print(f"  {i}. {note.title}")
        
        links_count = Link.query.count()
        print(f"\n链接关系：{links_count} 条")
        print("=" * 50)

if __name__ == '__main__':
    init_data()

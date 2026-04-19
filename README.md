# 网吧管理系统 Demo

一个面向单店本地部署的网吧管理系统演示项目，使用 `Flask + SQLite` 构建，包含：

- 管理员后台
- 收银/前台工作台
- 会员管理
- 终端管理
- 上机开台
- 按分钟实时计费
- 下机结算
- 前台充值
- 角色权限控制

## 启动方式

```bash
pip install -r requirements.txt
python app.py
```

启动后打开：

- [http://127.0.0.1:5000/login](http://127.0.0.1:5000/login)

## 演示账号

- 管理员：`admin / admin123`
- 收银员：`cashier / cashier123`

## 演示数据

- 会员：`张三 / 13800000001 / VIP1001 / 初始余额 100`
- 终端：`PC-01` 到 `PC-04`

## 测试

```bash
python -m pytest tests -q
```

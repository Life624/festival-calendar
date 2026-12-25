# 中国大陆节日（修订版）

二十四节气与各类节日的 iCalendar 订阅，由鹿鹿维护，自动更新。

## 订阅方法（iPhone）

1. 复制订阅链接：

   ```
   https://life624.github.io/festival-calendar/festivals.ics
   ```

   备用链接（内容相同）：`https://raw.githubusercontent.com/Life624/festival-calendar/main/festivals.ics`、`https://cdn.jsdelivr.net/gh/Life624/festival-calendar@main/festivals.ics`

2. iPhone 打开「设置 → 日历 → 账户 → 添加账户 → 其他 → 添加已订阅日历」，粘贴链接即可。
3. 之后日历会自动同步更新，不需要换链接。

## 内容

- **二十四节气**：按每年实际交节日期（北京时间）
- **传统节日**：春节、元宵节、清明节、端午节、七夕、中元节、中秋节、重阳节、腊八节、北方小年、南方小年、除夕
- **公历节日**：元旦、妇女节、植树节、劳动节、青年节、母亲节、儿童节、父亲节、建党节、建军节、教师节、国庆节、国家公祭日
- **外来节日**：情人节、愚人节、万圣节、感恩节、平安夜、圣诞节

不含调休上班日与个人生日。法定假期与调休请用苹果自带的「中国大陆节假日」日历，两者可搭配使用。

## 更新规则

- 每年 1 月 1 日（Asia/Shanghai）由 GitHub Actions 自动运行 `generate.py` 重新生成并提交。
- 生成范围：**过去 5 年 + 当年 + 未来 4 年**，共 10 年。例如 2027 年生成 2022–2031 年，2028 年滚动更新为 2023–2032 年。
- 节气由 [sxtwl](https://pypi.org/project/sxtwl/) 计算，农历节日由 [lunardate](https://pypi.org/project/lunardate/) 换算；母亲节为 5 月第 2 个周日，父亲节为 6 月第 3 个周日，感恩节为 11 月第 4 个周四。
- 初始文件在 2026 年 12 月以 `FESTIVAL_BASE_YEAR=2027` 生成，覆盖 2022–2031 年，与 2027 年 1 月 1 日自动运行的结果一致（除生成时间戳外）。

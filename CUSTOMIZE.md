# GitHub 个人主页模板使用指南

这是一份可复用的 GitHub Profile README 模板。教程中的名称、用户名、地点、邮箱、公司和项目均使用占位符，不包含模板维护者的个人信息。

## 1. 创建个人主页仓库

新建一个公开仓库，并让仓库名与 GitHub 用户名完全相同。例如用户名为 `YOUR_USERNAME`，仓库地址应为：

```text
YOUR_USERNAME/YOUR_USERNAME
```

把本项目的文件推送到该仓库后，根目录的 `README.md` 会显示在 GitHub 个人主页。

## 2. 项目文件

- `README.md`：个人主页展示内容。
- `assets/`：随仓库发布的图片、图标等静态资源。
- `scripts/update_stats.py`：读取统计表的字段，并更新脚本支持的 GitHub 数据。
- `.github/workflows/update-stats.yml`：定时运行统计脚本并提交数据变化。
- `CUSTOMIZE.md`：当前这份通用教程，不参与个人主页展示。
- `example.md`：覆盖全部展示模块的脱敏成品模板，可复制后替换占位符。

## 3. 修改个人展示内容

### 顶部介绍与联系方式

顶部使用居中 HTML 容器展示名称、邮箱和社媒徽章。下面是脱敏后的邮箱与黑色抖音徽章示例：

```html
<div align="center">

# Hi, I'm YOUR_NAME 👋

<p>
  <a href="mailto:YOUR_EMAIL@example.com"><img src="https://img.shields.io/badge/Email-YOUR_EMAIL%40example.com-168de2?logo=maildotru&logoColor=white&labelColor=111827" alt="Email" /></a>
  <a href="YOUR_DOUYIN_PROFILE_URL"><img src="https://img.shields.io/badge/抖音-YOUR_NAME-000000?logo=tiktok&logoColor=white&labelColor=111827" alt="抖音" /></a>
</p>

</div>
```

- `<a href="mailto:...">` 决定点击邮箱徽章后打开的收件地址。
- Shields.io 图片地址中的邮箱是显示文字，`@` 应编码成 `%40`。
- 徽章文字中的空格应编码成 `%20`，例如 `YOUR%20NAME`。
- 抖音徽章的 `labelColor=111827` 与邮箱左侧媒体名背景一致，右侧的 `000000` 保持黑色，`logo=tiktok` 提供白色图标。
- `href="YOUR_DOUYIN_PROFILE_URL"` 应替换为浏览器中可以直接打开的完整个人主页链接。
- 删除某个完整的 `<a>...</a>` 即可移除对应联系方式；复制一行并修改链接、徽章文字、颜色与 `logo` 参数即可增加其他平台。

邮箱和社媒主页都是公开信息。发布前请确认愿意长期公开，并清理分享链接中不必要的临时令牌或追踪参数。

### Tech Stack

每个 `<img>` 标签代表一枚技术徽章或图标。可以删除不需要的项目，参考 [Shields.io](https://shields.io/) 使用在线徽章，也可以把自定义图片放进仓库。

推荐按资源用途分类：

```text
assets/
├── company/
└── tech-stack/
    ├── agent/
    ├── cloud-native/
    ├── language/
    ├── middleware/
    ├── observability/
    ├── storage/
    └── tool/
```

在 README 中使用相对路径引用自定义图标：

```html
<img src="./assets/tech-stack/language/your-logo.svg"
     alt="TECH_NAME"
     title="TECH_NAME"
     height="20" />
```

- `src`：仓库根目录到图片的相对路径。不要填写本机绝对路径、网盘路径或 `file://` 地址。
- `alt`：图片无法加载时显示的替代文字，也有助于无障碍阅读。
- `title`：鼠标悬停时显示的技术名称，可选。
- `height`：控制显示高度。与 Shields.io 徽章混排时可从 `20` 像素开始调整。

#### SVG 还是 PNG

| 格式 | 适用场景 | 特点 |
| --- | --- | --- |
| SVG | Logo、图标、简单线条图形 | 文件通常更小，任意缩放仍清晰，适合技术栈图标 |
| PNG | 截图、照片、复杂纹理，或没有可靠矢量源时 | 兼容性好，但放大后可能模糊，文件通常更大 |

同一图标同时提供 SVG 和 PNG 时，一般优先使用可信、内容简单的 SVG。提交 SVG 前应以文本方式检查内容，确认不含 `<script>`、外部资源地址、事件处理属性或不必要的个人元数据。PNG 建议保留透明背景，并准备显示尺寸约两倍的像素分辨率，以便在高分辨率屏幕上保持清晰。

文件名建议使用小写字母和连字符，例如 `your-logo-blue.svg`。替换图片时尽量保持路径不变，这样无需同步修改 README。

#### 在文本中嵌入小图标

下面的写法创建的是文字链接，点击文字后才会打开图片，不会把图片显示在文本中：

```markdown
[PROJECT_NAME](./assets/company/company-logo.svg)
```

Markdown 图片语法 `![PROJECT_NAME](...)` 可以显示图片，但不方便控制行内尺寸。需要将 Logo 嵌入一句话时，推荐使用 HTML，并把高度设置为 `14`～`18` 像素：

```html
- <img src="./assets/company/company-logo.svg"
       alt="COMPANY_NAME"
       title="COMPANY_NAME"
       height="16" /> Contributor to [PROJECT_NAME](https://github.com/OWNER/REPOSITORY) — One-line description
```

这里的图片只负责展示，`[PROJECT_NAME](...)` 负责跳转到项目页面。若希望图标本身也能点击，可以在图片外包一层链接：

```html
<a href="https://example.com">
  <img src="./assets/company/company-logo.svg" alt="COMPANY_NAME" height="16" />
</a>
```

行内图标应尽量使用接近正方形的 Logo；过宽的横向 Logo 即使高度较小，也可能占用过多文本空间。

### 两列经历区

工作经历与开源经历使用原生 HTML 表格并排展示：左列宽度为 `50%`，右列为 `48%`，`valign="top"` 让两列内容从顶部对齐。表格内部保留空行，以确保 GitHub 能继续解析标题和 Markdown 列表。

```html
<table>
<tr>
<td valign="top" width="50%">

#### 💼 Work Experience

<p>
<img src="./assets/company/company-logo.svg" alt="COMPANY_NAME" title="COMPANY_NAME" height="16" /> <strong><a href="https://example.com">COMPANY_NAME</a></strong> -- <code>ROLE</code> -- <code>20XX.XX to Present</code><br/>
</p>

</td>
<td valign="top" width="48%">

#### <img src="./assets/tech-stack/tool/terminal-icon.svg" alt="Terminal" title="Terminal" height="17" /> Open Source Experience

- <img src="./assets/company/project-logo.svg" alt="PROJECT_NAME" title="PROJECT_NAME" height="16" /> **Maintainer of [PROJECT_NAME](https://github.com/YOUR_USERNAME/YOUR_REPOSITORY)** — One-line description
- <img src="./assets/company/project-logo.svg" alt="PROJECT_NAME" title="PROJECT_NAME" height="16" /> **Contributor to [PROJECT_NAME](https://github.com/OWNER/REPOSITORY)** — Main contribution

</td>
</tr>
</table>
```

- 工作经历放在左侧 `<td>` 的 `<p>` 中；增加多条时，每条末尾加入 `<br/>`。
- 公司名可以用 `<strong>` 加粗，岗位和日期可以用 `<code>` 突出显示。
- 开源经历放在右侧 `<td>` 中，继续使用以 `-` 开头的 Markdown 列表。
- 请根据真实角色使用 Maintainer、Committer、Contributor 或 Creator 等描述。
- 暂无某类经历时可以写简短说明；不要删除 `<td>`、`</td>`、`<tr>` 或 `</table>` 等配对标签。

## 4. 按需配置 GitHub Activity（可选）

正式 `README.md` 默认不展示统计区；`example.md` 保留了完整示例。需要启用时，可把示例中的整个 `<div align="center">...</div>` 统计区复制到 README 底部。

统计表的表头就是脚本配置。可以增删或调换列，脚本会识别支持的字段并只请求需要的数据。例如：

```markdown
<!-- STATS:START -->
| Repositories | Commits | Pull Requests | 自定义 |
| :---: | :---: | :---: | :---: |
| 0 | 0 | 0 | 手动填写的内容 |
<!-- STATS:END -->
```

脚本支持以下字段及常用别名：

| 数据 | 可用表头示例 | 说明 |
| --- | --- | --- |
| 公开仓库数 | `Repositories`、`Public Repositories`、`仓库` | GitHub 个人资料中的公开仓库数 |
| 提交数 | `Commits`、`提交` | GitHub 可搜索到的公开默认分支提交数 |
| Pull Request 数 | `Pull Requests`、`PRs`、`拉取请求` | 该用户公开发起的 PR 数 |
| 收到的 Star | `Stars`、`Stars Received` | 本人拥有的公开仓库收到的 Star 总数 |
| Followers | `Followers`、`关注者` | 关注者数量 |
| Following | `Following`、`正在关注` | 正在关注的用户数量 |
| 收到的 Fork | `Forks`、`Forks Received` | 本人拥有的公开仓库收到的 Fork 总数 |
| Issue 数 | `Issues`、`议题` | 该用户公开发起的 Issue 数 |
| 公开 Gist 数 | `Gists`、`Public Gists` | 公开 Gist 数量 |

不在支持列表中的表头会被视为自定义字段，其原有值保持不变。某个 GitHub API 请求临时失败时，对应列也会保留旧值，其他可用字段仍会继续更新。

启用统计区后，请勿单独删除或重命名 `<!-- STATS:START -->` 和 `<!-- STATS:END -->`；脚本依靠它们定位统计表。统计区域应包含且只包含一行表头、一行对齐设置和一行数据。

若两个标记都不存在，脚本会把统计展示视为已关闭并安全跳过；若只剩一个标记，则会报错，避免意外改坏 README。

在本地预览更新效果：

```bash
python3 scripts/update_stats.py --username YOUR_USERNAME
```

脚本只使用 Python 标准库。GitHub Actions 会自动从仓库所有者获得用户名，并使用仓库提供的 `GITHUB_TOKEN`，无需把个人访问令牌写进项目。

## 5. 自动更新

`.github/workflows/update-stats.yml` 默认每天运行一次，也可以在仓库的 Actions 页面手动触发。只有 README 数据发生变化时，工作流才会创建提交。

当正式 README 没有统计标记时，工作流仍可正常完成，但不会请求统计数据或创建提交。

如果默认分支启用了禁止机器人直接推送的分支保护规则，需要允许 GitHub Actions 写入，或自行把工作流改为创建 Pull Request。

## 6. 发布前隐私检查

提交前建议检查：

1. 是否仍有 `YOUR_NAME`、`YOUR_USERNAME`、`YOUR_EMAIL` 等占位符。
2. 工作经历、邮箱和社媒主页是否确实愿意公开。
3. 项目链接是否指向正确的公开仓库。
4. 社媒分享链接是否包含不必要的临时令牌、追踪参数或其他账户信息。
5. 是否误提交个人访问令牌、电话、内部链接或其他敏感信息。

不要把 Token 写入 README、脚本或工作流文件。需要额外密钥时，应通过仓库 Settings → Secrets and variables → Actions 配置。

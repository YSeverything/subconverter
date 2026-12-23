# subconverter-tuic-fix

基于 [`asdlokj1qpi233/subconverter`](https://github.com/asdlokj1qpi233/subconverter)（`asdlokj1qpi23/subconverter` 镜像的源码）构建的自用镜像，修复 TUIC 分享链接 `%3A` 解析问题。

## 修复内容

`src/parser/subparser.cpp` 的 `explodeTuic()` 原来先按字面 `:` 拆 `uuid:password`，再处理 `%XX` 解码。某些面板生成 TUIC v5 链接时会把分隔冒号编码成 `%3A`：

```
tuic://uuid%3Apassword@host:port?...
```

导致 uuid/password/server/port 全部解析错位，输出的 Clash 节点 password 为空，mihomo 报：

```
tuic: either 'token' or both 'uuid' and 'password' must be set
dropped quarantined members: ...
```

补丁会在 userinfo 没有字面 `:` 时把第一个 `%3A`/`%3a` 还原成 `:`，并在拆分后对 password 做 URL 解码。

## 镜像

GitHub Actions 自动构建并推送到 GHCR：

```
ghcr.io/yseverything/subconverter:latest
ghcr.io/yseverything/subconverter:tuic-fix
```

支持 `linux/amd64`。

## 使用

把原来 compose / 运行命令里的镜像替换掉即可：

```yaml
services:
  subconverter:
    image: ghcr.io/yseverything/subconverter:latest
    container_name: subconverter
    ports:
      - "25500:25500"
    restart: always
```

```bash
docker pull ghcr.io/yseverything/subconverter:latest
```

如果包是私有的，先登录：

```bash
docker login ghcr.io -u YSeverything
```

## 说明

- 构建时固定了上游 commit（见 `Dockerfile` 的 `UPSTREAM_COMMIT`），上游更新后可改这个值重新构建。
- 补丁脚本 `tuic-fix.py` 可单独运行验证：`python3 tuic-fix.py src/parser/subparser.cpp`。

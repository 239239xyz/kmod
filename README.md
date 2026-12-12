# Airoha AN7581 / AN7583 软件源

Airoha **AN7581 / AN7583**（Nokia XG-040G-MD、XG-040G-MF 等）固件的**内核模块与插件软件源**，GitHub Pages 发布。

```
浏览：https://kmod.198168.xyz/
索引：https://kmod.198168.xyz/state.json
```

内容由 [ponwrt-airoha](https://github.com/239239xyz/ponwrt-airoha) 的 `KMOD 软件源` 工作流
自动编译推送，**不要手工改**。

## 为什么需要它

OpenWrt 的 kmod 在 apk 层被绑死在精确的内核版本上：

```
kmod-xxx  depends:  kernel (=6.18.60~<vermagic>-r1)
```

`vermagic` 默认是「`.config` 里所有 `=y/=m` 排序后的 md5」——固件和 kmod 两份配置不同，
版本号就对不上；官方源里的 airoha kmod 更是另一个内核，同样装不上。

本项目把 vermagic 改成

```
md5( 内核 tarball hash + target/linux/{airoha,generic} 全部文件内容 hash )
```

只与「内核源码 + 板级补丁」有关。固件与本源用同一份算法、同一上游提交，版本号一致；
补丁一变，目录名跟着变，新旧 kmod 不会混装。

## 怎么用

固件已内置源地址（`/etc/apk/repositories.d/90-kmod.list`），刷好机直接：

```sh
apk update
apk add kmod-tun
apk add luci-app-tailscale-ng
```

> **只建议 `apk add`，不要 `apk upgrade`。**
> 索引里已强制排除 `kernel` / `libc` / `base-files`，但整机升级请刷固件。

## 目录结构

```
snapshot/targets/airoha/an7581/<内核版本~vermagic-r1>/
├── packages.adb     已签名索引（apk 认这个）
├── index.json       包名 → 版本
├── index.html       包列表页（搜索 + 类型过滤）
├── *.buildinfo      构建配置 / feeds 版本
└── *.apk            包本体
state.json           最新版本、上游提交、保留列表
scripts/index.py     生成首页与每版本页
CNAME                自定义域名
```

目录名里的 `~vermagic` 必须与固件内核一致；两边都由同一个上游提交驱动，正常不会错开。

## 发布内容

清单在构建仓库的 [kmods.list](https://github.com/239239xyz/ponwrt-airoha/blob/main/kmods.list)（本仓库的同名文件只是占位），共 **90 条**，按功能分组：

| 组 | 内容 |
|---|---|
| 一、内核模块 | 隧道/VPN、虚拟接口、nftables、USB、存储、拨号、流控 |
| 二、组网 / 远程 | Tailscale、ZeroTier、WireGuard、frpc、ttyd |
| 三、DNS | MosDNS、SmartDNS、AdGuardHome、DDNS |
| 四、网络工具 | UPnP、WOL、natmapt、banip |
| 五、共享 / 存储 | Samba4、hd-idle |
| 六、IPTV / 授权 | rtp2httpd、vlmcsd |
| 七、主题 | maofan 主题 + 设置面板 + 数据包 |

只编清单里的包（不再编一千多个 kmod），一轮构建约 **40–50 分钟**。
ONU 菜单、dufs、p910nd 不在源里：它们要么固件自带，要么依赖 Rust 工具链太费时间。

实际发布的包更多：脚本会**自动补齐依赖闭包**。

**系统包强制排除**：`kernel`、`libc`、`base-files`、`libgcc1`、`libpthread`、`librt`、
`libatomic1`、`libxtables12`、`luci-base` 等由固件提供，索引里一旦出现就构建失败。

## 保留策略

**只保留最近 3 个内核版本目录**，第 4 个出现时自动删最旧。

| 项 | 数值 |
|---|---|
| 单版本 | 约 40–50 MB |
| 3 个版本 | 约 130 MB |
| Pages 上限 | 1 GB 站点 / 100 GB 月流量 |

## 签名

- 私钥只存在于构建仓库的 secret `PONWRT_APK_PRIVATE_KEY`（EC P-256）
- 公钥随固件下发：`/etc/apk/keys/kmod-core.pem`
- 推送前自检：`apk verify --keys-dir … packages.adb` 必须返回 `OK`，否则不推送

## 怎么更新

1. 在构建仓库改 `kmods.list`（和在用的包名列表）；
2. 如果包不在官方 feed，需要在工作流里加一句 `git clone`（第三方仓库**不锁版本**，每次构建拉最新）；
3. 跑 `KMOD 软件源` 工作流并勾 **force**（否则会被“上游未变”跳过）；
4. 推送后 Pages 自动重建，几分钟内生效。

**更新节奏**：源跟着固件走——只有上游三个仓库（ponwrt / pon-drivers / pon-userspace）
有更新时才自动重建，重建时会顺带把第三方插件拉到最新。第三方插件自己更新不会触发重建。

## 常见问题

| 现象 | 原因 |
|---|---|
| `kernel` 版本不符 | 固件与本源不是同一次上游提交，等两边一起构建 |
| `apk add` 找不到包 | 不在白名单，或旧版本目录已被清理 |
| `UNTRUSTED signature` | 固件缺 `kmod-core.pem`，或索引来自别的密钥 |
| 站点 404 | DNS / 证书或 Pages 构建中，看 Actions 里的 `pages build and deployment` |

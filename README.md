# PonWrt 软件源

Airoha **AN7581 / AN7583**（Nokia XG-040G-MD、XG-040G-MF 等）固件的**内核模块与插件软件源**，
GitHub Pages 发布。

```
浏览：https://kmod.198168.xyz/
索引：https://kmod.198168.xyz/state.json
```

内容由 [ponwrt-airoha](https://github.com/239239xyz/ponwrt-airoha) 的 `KMOD 软件源` 工作流
自动编译推送，**不要手工改本仓库的文件**（除了 `scripts/index.py`）。

## 为什么需要它

固件是精简版，只带系统必需的组件，第三方应用一概不打包。想要什么得自己装——但装不上：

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
apk add luci-app-tailscale-ng luci-i18n-tailscale-ng-zh-cn
```

> **只建议 `apk add`，不要 `apk upgrade`。**
> 索引里已强制排除 `kernel` / `libc` / `base-files`，但整机升级请刷固件。

## 目录结构

```
snapshot/targets/airoha/an7581/<内核版本~vermagic-r1>/
├── packages.adb     已签名索引（apk 认这个）
├── index.json       包名 → 版本
├── index.html       包列表页（搜索 + 分组 + 复制命令）
├── *.buildinfo      构建配置 / feeds 版本
└── *.apk            包本体
state.json           最新版本、上游提交、保留列表
scripts/index.py     生成首页与版本页（推送后自动执行）
CNAME                自定义域名
```

目录名里的 `~vermagic` 必须与固件内核一致；两边都由同一个上游提交驱动，正常不会错开。

## 发布内容

清单在构建仓库的 [kmods.list](https://github.com/239239xyz/ponwrt-airoha/blob/main/kmods.list)
（本仓库的同名文件只是占位），共 **89 条**，按功能分组：

| 组 | 数量 | 内容 |
|---|---|---|
| 一、内核模块 | 39 | 隧道/VPN、虚拟接口、nftables、USB、存储、拨号、流控 |
| 二、组网 / 远程 | 14 | Tailscale、ZeroTier、WireGuard、frpc、ttyd |
| 三、DNS | 12 | MosDNS、SmartDNS、AdGuardHome、DDNS |
| 四、网络工具 | 10 | UPnP、WOL、natmapt、banip |
| 五、共享 / 存储 | 5 | Samba4、hd-idle |
| 六、IPTV / 授权 | 6 | rtp2httpd、vlmcsd |
| 七、主题 | 3 | maofan 主题 + 设置面板 + 数据包 |

实际发布的包更多：脚本会**自动补齐依赖闭包**。当前一版发布 **205 个包**（81 个 kmod
+ 124 个插件和依赖库），共约 58 MB。

**系统包强制排除**：`kernel`、`libc`、`base-files`、`libgcc1`、`libpthread`、`librt`、
`libatomic1`、`libxtables12`、`luci-base` 等由固件提供，索引里一旦出现就构建失败。

## 保留策略

只保留**最近 3 个内核版本**，第 4 个出现时自动删最旧。

| 项 | 数值 |
|---|---|
| 单个版本 | 约 58 MB（205 个包） |
| 3 个版本 | 约 175 MB |
| Pages 上限 | 1 GB 站点 / 100 GB 月流量 |

## 签名

- 私钥只存在于构建仓库的 secret `PONWRT_APK_PRIVATE_KEY`（EC P-256）
- 公钥随固件下发：`/etc/apk/keys/kmod-core.pem`
- 推送前自检：`apk verify --keys-dir … packages.adb` 必须返回 `OK`，否则不推送

## 怎么更新

**更新节奏**：源跟着固件走。

```
固件上游有更新 → PonWrt 云编译成功 → 自动触发本源重建（拉第三方最新版）
固件没更新     → 源不动
第三方插件更新 → 不触发任何构建
```

想立刻更新，在构建仓库手动跑一次 `KMOD 软件源` 并勾 **force**。

**加/去一个包**：只改构建仓库的 `kmods.list`，然后重跑一次 `KMOD 软件源`（勾 force）。
工作流会把它里面的 `kmod-*` 当内核模块、其余当插件，自动拼出 `CONFIG_PACKAGE_<包名>=y`。

## 常见问题

| 现象 | 原因 |
|---|---|
| `kernel` 版本不符 | 固件与本源不是同一次上游提交，等两边一起构建 |
| `apk add` 找不到包 | 不在白名单，或旧版本目录已被清理 |
| `UNTRUSTED signature` | 固件缺 `kmod-core.pem`，或索引来自别的密钥 |
| 站点 404 | DNS / 证书或 Pages 构建中，看 Actions 里的 `pages build and deployment` |
| 页面还是旧版 | Pages 构建排队中，等 1–2 分钟；或浏览器缓存，硬刷 |

## 许可

本站分发的二进制包由以下公开源码编译而来：

- 上游固件源码：[pbs05/ponwrt](https://github.com/pbs05/ponwrt)
- 构建配置与工作流：[Ponwrt-airoha](https://github.com/239239xyz/ponwrt-airoha)

本项目为非官方项目。部分固件组件版权归原厂原作者所有，随固件整体分发；所需源码均从公开
仓库获取。

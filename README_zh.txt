PUERTO BRAVO: LEY DEL ASFALTO（布拉沃港·沥青法则）
一款开放世界音频游戏，支持简体中文、西班牙语、英语、越南语、巴西葡萄牙语、俄语、波兰语和德语，完全无障碍。版本 1.8.12。
全程靠听觉游玩，可以用键盘，也可以用 Xbox 或 PlayStation 手柄。

开始游戏
  运行 PuertoBravo.exe，无需安装。
  请戴上耳机，并打开读屏软件（NVDA 或 JAWS）。
  如果没有读屏软件，游戏会用 Windows 语音朗读。
  在游戏中随时按 F1，可以听到按键和手柄按钮的说明。

手册
  手册在 data\docs 文件夹中，也可以从游戏主菜单打开：
    manual_zh.html            完整手册，可按标题浏览。
    teclas_zh.html            全部按键和全部手柄按钮。
    cambiar_sonidos_zh.html   如何更换音效和音乐。
    editor_mods_zh.html       模组编辑器手册。
    servidor_zh.html          服务器与在线游玩说明。
    novedades_zh.html         各版本更新说明（简体中文）。
  更新说明另有西班牙语和英语版：novedades_es.html、novedades_en.html。
  每份指南也有西班牙语版：文件名以 _es 结尾的那些。

语言
  游戏跟随 Windows 的语言。你可以在“选项”的第一行“语言”中选择。

和朋友一起玩
  在游戏中按 M 打开手机，进入“与朋友一起游玩”。由你自己的游戏开设房间，可以设密码，
  也可以不设，然后把地址告诉朋友。
  手册中关于和朋友一起玩的一节有详细说明。

更新
  在游戏中打开“选项”→“更新”，可以选择从哪里更新。
  在“选项”→“更新”→“组件”中，可以找到不必等新版本就单独发布的语言、语音、指南、音效包
  和模组。
  你的存档、选项、音乐和模组都不会被改动。

出了问题怎么办
  游戏会把每次运行的情况记录在 data\logs 文件夹中，每次运行一个文件夹，名称里带有日期和
  时间，只保留最近五次，不含任何个人数据。
  把出问题那次运行的文件夹压缩成 ZIP 发过来，并说明你当时在做什么：
    https://github.com/hxebolax/PuertoBravo/issues
    或者在 Mastodon 上：https://comunidad.nvda.es/@HXeBoLaX
  游戏中发现异常时，按 F12 会在日志的这个时间点做一个标记。

人工智能（可选）
  街上的人可以用人工智能来回答你。在“选项”→“人物与人工智能”中开启。在那里也可以下载一个
  不联网也能用的免费模型。Google AI Studio、OpenAI、Anthropic 等服务同样可用。

制作模组
  运行 EditorMods.exe。这是一个可以用读屏软件操作的编辑器。
  F1 打开它的手册，Ctrl+H 解释每个字段。

你的文件
  data\partidas           你的存档。
  data\config             你的选项。
  data\radio\mi_musica    你的音乐，供“我的音乐”电台使用。
  data\mods               模组。
  如果把游戏转给别人，不要把 data\partidas 和 data\config 一起给出去。

系统要求
  Windows 10 或 11，以及立体声耳机。

  在 Mac 上玩？Urh2006 自己维护着一个适用于 macOS 和 VoiceOver 的社区版本，
  提供 Apple Silicon 和 Intel 的下载：https://github.com/Urh2006/PuertoBravo
  它不是官方版本。非常感谢这份工作和长期的维护。

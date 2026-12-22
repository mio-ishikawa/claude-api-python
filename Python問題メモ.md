1.web_feth（web取得ツール）はanisotropicのサーバーで実行されるサーバ側のツール

3.データベースからの会話の履歴を呼び出す場合は、古い順に並べなおしてからmessagesに入れる。

4.stop_reason: pause_turn    「サーバー側でツールを実行している途中だけど、いったん区切って返すよ」という意味。止まった買いというをそのままassistantのメッセージとして足してリクエストを送りなおすことでClaudeがターンを続ける。

6.組み込みのツール（コード実行のツール）を使えば、CSV からグラフを作れるようになる
コード実行ツール　Anthropicが用意したサンドボックスのコンテナの中でClaudeがPythonなどのコードを実行できる、サーバ側のツール。

8.ストリーミングではJSONは少しずつ破片ごと(partial_json)に送られてくるのでつなげてcontent_block_stopを受けてから解析する。

11.PostToolUseのフックはツールの実行の後に決まって行わせたいときに使う
　 Stopのフックはエージェントが応答を終えようとするときに実行される。

15.thinkingは思考の内容、textは回答の本文
thinking={"display": "omitted"}はthinkingを返事に見せない設定。

17.additionalContext フックの戻り値に入れるコンテキスト
SessionStartのフックはセッションを始めたときだけでなく、再開したときにも発火される。

42.✖ちょっとよくわからない　hookSpecificoutput　フックの種類ごとの専用の項目

43.　persistSession 会話の記録（.jsonlファイル）をディスクに保存するかどうかを決めるオプション

48.コールバックとは、自分で書いた関数をSDKに渡しておき、あとでSDKのほうから呼んでもらう仕組み
UserPromptSubmit  利用者がメッセージを送った瞬間、Claudeが読む前に動くフック

11.thinking={"type": "adaptive", "display": "summarized"}
adaptibe どれだけ考えるかをClaudeが決める
summarized　thinkingの中身を要約で返す、空はomitted
★omittedにするとサーバは思考の要約を流さず著名だけを送るため解答本文のストリーミングが速く始まる。

21.permission_mode　ツールを使うときに、どれくらい許可を確認するか

64　continue_conversation=True　このフォルダで一番最近の会話の続きから始めるためのオプション
SessionStore　自分のマシンの中にある共有のストレージにも移すためのアダプター。どのコンテナに依頼が届いても同じsession_idで前の会話を読み込める。
session_idを一括管理するのではなくコンテナごとにしか保存されていない会話の履歴を一括管理するためにSessionStoreは使われる。

52 PythonSDKは429, 500のエラーを既定で2回短い指数バックオフで再試行する。
既定のクライアントを5回のルールで呼ぶと1回の依頼が最大15回になる

56 disable_parallel_tool_useはClaudeが1回の返事で、ツールを同時に何個も呼ぶのを禁止する設定。

5　disallowedTools　サブエージェントに使わせたくないツールを受け継いだツールの一覧から取り除いてサブエージェントのセッションにそもそも存在しなくする。

21 allowed_toolsは `mcp__サーバー名__ツール名` で渡さないといけない
MCPサーバとは別のマシンや別のプロセスではない。
自分のPythonのプロセスの中で動くツールをまとめた入れ物

28　親エージェントは以来の内容とサブエージェントのdescriptionの内容を照らし合わせて委任するかを決める。

42 PythonのSDKのタイムアウトの規定時間は10分。時間切れの呼び出しも2回まで送りなおす。

29 Messages APIレスポンスのcontentにはthinking, text, tool_useブロックがある。返ってくるブロックの並び順は決まっていないため、特定のブロックの値を使用したい場合は全て探してあげる必要がある。

5 プラグイン　ClaudeCodeの機能をまとめて配るためのフォルダ。中身はスキル、MCPサーバ、フック、サブエージェント

7 PreCompactフック　コンパクト（古い会話の履歴を要約）の前に発火

8 Pydantic　データの形を定義して実行中に検査するライブラリ。

15 ハーネス　モデルの周りで、モデルを動かすためのの仕組み全部のこと
ループ、ツール実行、履歴管理、権限判定など

16 CLI　Command Line Interface ターミナルに文字を打って操作するプログラムのこと　git, cargo, python, claudeなど。
CI　Continuous Integration 継続的インテグレーション
コードをpughしたときにテストやビルドを自動で走らせる仕組みのこと。
allowed_tools="Edit(パス)"　EditだけでなくWriteやNotebookEditなど、ファイルを書く仕組みのツール全てに効く。

65  fork_session Trueでものとセッションの履歴を移した新しいセッションを作りそこから先を別に進める。

31 tool_choiceの
type: auto
disable_parallel_tool_use: true
を一緒に指定すると、応答で呼ぶツールが最大1つになる。

34 リクエストのcontentのtype　このデータのタイプを入れるよという宣言
typeと実際のデータの型が異なっていたら400のinvaild_request_errorで失敗する
type: base64の場合は画像をbase64にエンコードした文字列をdataに入れないといけない
データのタイプをurlにするならtype: urlにしないといけない

35 keep ツールの結果を消すときに「消さずに残しておく、直近のツールの呼び出しの件数」を指定する
clear_at_least　消すなら、一度に最低これだけのトークンを消すという下限
またこれだけ消せないときは、なにも消さない

40 CLAUDE_CODE_MAX_SUBAGENT_SPAWN_DEPTH　メインのエージェントの下に何層までサブエージェントを入れ子にできるかの上限、既定は3層

54　RateLimitError　APIが送ってくる量が多すぎると断ったときにPythonSDKが上げる429の例外
レート制限　一定の時間にAPIへ送れる量の上限超えると429を返す
★公式はAnthropicのエラーの種類を区別しない際思考とフォールバックのロジックを結合の欠陥としている

61　stop_reason: "refusal" この依頼にはこたえられないと断って止まったことを表す
is_harmhul: True 有害かどうかの状態。これがTrueになると安全な側に倒れる

4　ルールや強制したいことをuserメッセージに入れるとAIはどこからどこまでがユーザの言葉かの区別があいまいになる。

69　enable_file_checkpointing: true EditやWriteでファイルを変える前に、SDKが自動で控えを取る設定
rewind_files() 控えたUUIDを渡すとSDKがその時点の後に作ったファイルを削除し、その時点の内容にファイルを戻す。

6 429 rate_limit_errorの時についてくるretry-after: 数値　は429のエラー時に再試行するのに待つべき秒数であり、再試行する回数ではない

34 529のOverloaded_errorはすべての利用者からのアクセスが集中してＡＰＩが一時的に過負荷になっている状態
429と同じように間隔を指数的に伸ばして再試行する

41　ツールの結果を返すuserメッセージではtool_resultのブロックをcontentの配列の先頭に置かないといけない
その前に他のブロックを置くと400エラーになる

58 構造化出力ではキーはstrのようにtype指定できない。

11 stop_sequences この文字列が出てきたらそこで出力を止めてと指定する項目
これを指定すると指定した文字列が出てきたらstop_reasonでstop_sequenceとなる。

25 SSE (Server-Sent Events) 1本のHTTPの接続の上で、少しずつ続けてデータを送る仕組みのこと。MessagesAPIのストリーミングはSSEで届く。

32 denyのBashはClaudeが書いたコマンドの文字列が、その形に一致しないと権限を止めることはできない。

33 setting_sources: エージェントを起動するときに、ディスクの上にある Claude Code の設定ファイルを、どこから読み込むかを選ぶオプション
"user" ~/.claude/ 自分のパソコン全体の設定
"project" CLAUDE.md, .claude/ そのプロジェクトの設定（gitでチームと共有）
"local" CLAUDE.local.md, .claude/settings.local.json そのプロジェクトの自分だけの設定

39 FilesAPIのファイルは種類ごとに参照するブロックが決まっている。
documentブロック　PDF, text
image JPEG, PNG, GIF, WebP　
sourceにはtype: file, file: file_id　が入る

40　トランスポート　メッセージを運ぶ通り道（選び方）
stdio Standard input/output　どのプログラムも起動時に最初から持っている3本の通り道のこと　（stdin標準入力・stdout標準出力・stderr標準エラー出力）
sys.stderr Pythonの標準エラーのオブジェクト

62 stop_reason:refusalで応答を拒された場合は別のモデルで再試行する。
拒否はエラーではなく、安全のための通常の応答。

39 tool_choiceでツールの呼び出しを強制すると、応答はtool_useのブロックから始まり、thinkingブロックは出ない。tool_choice: autoだとモデルは考えてからツールを呼ぶようになる。

30　count_tokens 送る前のリクエストの`入力トークン数`だけを調べるためのAPI。

32 サンドボックス　プログラムを触れる範囲を制限した囲いの中で動かす仕組み。

43 presistSession セッションの会話の履歴をディスクに残した良くない場合にFalseにするとディスクに記録を残さない設定になる

### Typescript
61 Zod　Typescriptで使うデータの形を定義して実行中に検査するライブラリ。
OutputFormat() Zodの定義からAPIに臆するスキーマを作る。
parse()　応答を検証して、定義通りに型の付いた結果をparsed_outputで返す。

## 攻略法
messagesAPIかAgentSDKかManagedAgentsか
根本の問題点は何か、どう改善したいのか
ストリーミングか
エラーの種類　タイムアウト、invalid_requesut, サーバm, ネットワーク, レート制限

Claudeは基本ステートレスやから会話を続けたい場合は今の会話と今までの会話の履歴を一緒に送ってあげる必要がある。

ファイルのパスが書いてあったら注意してみる　user, project, local子のどれかを見極める
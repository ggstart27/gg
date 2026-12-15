--!nocheck
-- StoryCamera: камера по кадрам, скрытый интерфейс и зелёный кадр-метка для синхронизации записи.
-- Кладётся в StarterPlayer > StarterPlayerScripts. Данные истории вставляет roblox/make_roblox.py.
local Players = game:GetService("Players")
local RunService = game:GetService("RunService")
local StarterGui = game:GetService("StarterGui")
local HttpService = game:GetService("HttpService")

local STORY = HttpService:JSONDecode(__STORY_JSON__)
local player = Players.LocalPlayer
local camera = workspace.CurrentCamera

-- прячем весь интерфейс Roblox, чтобы кадр был чистым
for _ = 1, 20 do
	local ok = pcall(function()
		StarterGui:SetCoreGuiEnabled(Enum.CoreGuiType.All, false)
		StarterGui:SetCore("TopbarEnabled", false)
	end)
	if ok then break end
	task.wait(0.25)
end

local gui = Instance.new("ScreenGui")
gui.Name = "StoryOverlay"
gui.IgnoreGuiInset = true
gui.ResetOnSpawn = false
gui.DisplayOrder = 100
gui.Parent = player:WaitForChild("PlayerGui")
local cover = Instance.new("Frame")
cover.Size = UDim2.fromScale(1, 1)
cover.BorderSizePixel = 0
cover.BackgroundColor3 = Color3.fromRGB(0, 255, 0) -- метка начала для roblox/finish.py
cover.Parent = gui
local hint = Instance.new("TextLabel")
hint.Size = UDim2.fromScale(1, 0.1)
hint.Position = UDim2.fromScale(0, 0.45)
hint.BackgroundTransparency = 1
hint.Font = Enum.Font.FredokaOne
hint.TextScaled = true
hint.TextColor3 = Color3.fromRGB(0, 120, 0)
hint.Text = "● REC — запись начнётся сама"
hint.Parent = cover

local function smooth(x)
	x = math.clamp(x, 0, 1)
	return x * x * (3 - 2 * x)
end

local shot, shotStart = 0, os.clock()
local function onShot()
	shot = workspace:GetAttribute("StoryShot") or 0
	shotStart = os.clock()
	local n = #STORY.scenes
	if shot >= 1 and shot <= n then
		cover.Visible = false
	elseif shot > n then
		cover.Visible = true
		cover.BackgroundColor3 = Color3.new(0, 0, 0)
		hint.Text = ""
	end
end
workspace:GetAttributeChangedSignal("StoryShot"):Connect(onShot)
onShot()

local function focusInfo(i, sc)
	local folder = workspace:FindFirstChild("StoryScenes") and workspace.StoryScenes:FindFirstChild("Scene" .. i)
	if not folder then return nil end
	local originX = folder:GetAttribute("OriginX") or 0
	local actor = folder.Actors:FindFirstChild("Actor" .. (sc.focus or 0))
	if actor and actor:FindFirstChild("HumanoidRootPart") then
		local hum = actor:FindFirstChildOfClass("Humanoid")
		local hrp = actor.HumanoidRootPart
		local feet = hrp.Position - Vector3.new(0, (hum and hum.HipHeight or 2) + hrp.Size.Y / 2, 0)
		return feet
	end
	return Vector3.new(originX, 0, 0)
end

-- те же движения камеры, что в 3D-движке blocky (одинаковые сценарии работают в обоих)
local function cameraFor(sc, t, feet)
	local p = math.clamp(t / math.max(sc.duration or 1, 0.01), 0, 1)
	local tgt = feet + Vector3.new(0, 3.2, 0)
	local mode = sc.camera or "orbit"
	local pos
	if mode == "wide" then
		pos = tgt + Vector3.new(-10 + p * 8, 9, 20)
		tgt = Vector3.new(tgt.X, feet.Y + 2.5, tgt.Z)
	elseif mode == "push" then
		local d = 17 - smooth(p) * 8 -- с 22 камера начинала снаружи комнаты (в кадре край потолка)
		pos = tgt + Vector3.new(0, 2 + d * 0.15, d)
	elseif mode == "closeup" then
		pos = tgt + Vector3.new(math.sin(p * 0.6) * 1.5, 1.6, 11 - p * 1.5)
		tgt += Vector3.new(0, 0.9, 0)
	elseif mode == "follow" then
		pos = tgt + Vector3.new(6, 5, 14)
	elseif mode == "top" then
		pos = tgt + Vector3.new(0.01, 26 - p * 6, 5) -- с 40 студов актёры были точками
	elseif mode == "low" then
		pos = tgt + Vector3.new(-4 + p * 8, -2.4, 9)
		tgt += Vector3.new(0, 2, 0)
	else -- orbit
		local a = -0.6 + p * 1.2
		pos = tgt + Vector3.new(math.sin(a) * 16, 6, math.cos(a) * 16)
	end
	return CFrame.lookAt(pos, tgt)
end

local portrait = (STORY.format or "short") == "short"
RunService:BindToRenderStep("StoryCamera", Enum.RenderPriority.Camera.Value + 1, function()
	camera.CameraType = Enum.CameraType.Scriptable
	local vp = camera.ViewportSize
	-- 62° по вертикали для портретного окна; для широкого окна под обрезку в 9:16 — тот же вертикальный угол
	camera.FieldOfView = portrait and 62 or 45
	local i = math.clamp(shot, 1, #STORY.scenes)
	local sc = STORY.scenes[i]
	local feet = focusInfo(i, sc)
	if feet then
		local t = shot >= 1 and (os.clock() - shotStart) or 0
		camera.CFrame = cameraFor(sc, t, feet)
	end
	if shot == 0 and vp.X > vp.Y and portrait then
		hint.Text = "● REC — окно широкое: finish.py вырежет центр 9:16"
	end
end)

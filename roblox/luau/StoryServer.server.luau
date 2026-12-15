--!nocheck
-- StoryServer: строит все сцены истории «В моём мире…» и ведёт таймлайн.
-- Кладётся в ServerScriptService. Данные истории вставляет roblox/make_roblox.py.
local Players = game:GetService("Players")
local Lighting = game:GetService("Lighting")
local HttpService = game:GetService("HttpService")
local RunService = game:GetService("RunService")

local STORY = HttpService:JSONDecode(__STORY_JSON__)

Players.CharacterAutoLoads = false -- в кадре только актёры, без игрока

-- Стандартные R15-анимации Roblox (из скрипта Animate и встроенных эмоций)
local ANIM = {
	idle = "rbxassetid://507766388",
	walk = "rbxassetid://507777826",
	run = "rbxassetid://507767714",
	jump = "rbxassetid://507765000",
	fall = "rbxassetid://507767968",
	sit = "rbxassetid://2506281703",
	wave = "rbxassetid://507770239",
	point = "rbxassetid://507770453",
	dance = "rbxassetid://507771019",
	dance2 = "rbxassetid://507776043",
	dance3 = "rbxassetid://507777268",
	cheer = "rbxassetid://507770677",
	laugh = "rbxassetid://507770818",
}
local EMOJI = { shock = "😱", sad = "😢", angry = "😡", love = "😍", think = "🤔", happy = nil, neutral = nil }

-- актёры не сталкиваются друг с другом (но стоят на земле)
local PhysicsService = game:GetService("PhysicsService")
local ACTOR_GROUP = "StoryActors"
pcall(function() PhysicsService:RegisterCollisionGroup(ACTOR_GROUP) end)
PhysicsService:CollisionGroupSetCollidable(ACTOR_GROUP, ACTOR_GROUP, false)

local SPACING = 600 -- сцены стоят рядом, каждая на своём «острове»
local root = workspace:FindFirstChild("StoryScenes")
if root then root:Destroy() end
root = Instance.new("Folder")
root.Name = "StoryScenes"
root.Parent = workspace

-- -------------------------------------------------------------- утилиты
local function rgb(hex, fallback)
	hex = hex or fallback or "#888888"
	hex = string.gsub(hex, "#", "")
	local r = tonumber(string.sub(hex, 1, 2), 16) or 128
	local g = tonumber(string.sub(hex, 3, 4), 16) or 128
	local b = tonumber(string.sub(hex, 5, 6), 16) or 128
	return Color3.fromRGB(r, g, b)
end

local function part(parent, size, pos, color, material)
	local p = Instance.new("Part")
	p.Anchored = true
	p.Size = size
	p.Position = pos
	p.Color = color
	p.Material = material or Enum.Material.SmoothPlastic
	p.TopSurface = Enum.SurfaceType.Smooth
	p.BottomSurface = Enum.SurfaceType.Smooth
	p.Parent = parent
	return p
end

local function rng(seed)
	return Random.new(seed)
end

-- окна: "lit" — ночью горят, "off" — ночь без света (lights:"off" в сцене), "day" — стекло
local function windowLook(win)
	if win == "lit" then return rgb("#ffd75e"), Enum.Material.Neon end
	if win == "off" then return rgb("#1a1f2e"), Enum.Material.SmoothPlastic end
	return rgb("#bfe3ff"), Enum.Material.Glass
end

local HOUSE_COLORS = { "#e74c3c", "#3498db", "#f1c40f", "#9b59b6", "#1abc9c", "#e67e22", "#ecf0f1", "#95a5a6" }

local function house(parent, r, origin, x, z, facing, win)
	local w, h, d = 8 + r:NextInteger(0, 4), 6 + r:NextInteger(0, 4), 8
	local c = origin + Vector3.new(x, 0, z)
	part(parent, Vector3.new(w, h, d), c + Vector3.new(0, h / 2, 0), rgb(HOUSE_COLORS[r:NextInteger(1, #HOUSE_COLORS)]))
	part(parent, Vector3.new(w + 1, 1, d + 1), c + Vector3.new(0, h + 0.5, 0), rgb("#5d4037"))
	part(parent, Vector3.new(w - 2, 1, d - 2), c + Vector3.new(0, h + 1.5, 0), rgb("#6d4c41"))
	local front = facing * (d / 2 + 0.1)
	part(parent, Vector3.new(1.8, 3.2, 0.3), c + Vector3.new(0, 1.6, front), rgb("#6d4c41"))
	for _, wx in ipairs({ -w / 2 + 1.8, w / 2 - 1.8 }) do
		part(parent, Vector3.new(1.6, 1.6, 0.3), c + Vector3.new(wx, h * 0.55, front), windowLook(win))
	end
end

local function tower(parent, r, origin, x, z, facing, win)
	local w, h, d = 9 + r:NextNumber() * 5, 18 + r:NextNumber() * 26, 9 + r:NextNumber() * 5
	local c = origin + Vector3.new(x, 0, z)
	local greys = { "#607d8b", "#78909c", "#455a64", "#8d6e63", "#546e7a" }
	part(parent, Vector3.new(w, h, d), c + Vector3.new(0, h / 2, 0), rgb(greys[r:NextInteger(1, #greys)]))
	local yy = 3
	while yy < h - 2 do
		local xx = -w / 2 + 1.6
		while xx < w / 2 - 1 do
			if r:NextNumber() > 0.25 then
				part(parent, Vector3.new(1.2, 1.6, 0.2), c + Vector3.new(xx, yy, facing * (d / 2 + 0.1)), windowLook(win))
			end
			xx += 2.4
		end
		yy += 3.2
	end
end

local function tree(parent, r, origin, x, z)
	local h = 3 + r:NextNumber() * 2
	local c = origin + Vector3.new(x, 0, z)
	local greens = { "#2ecc71", "#27ae60", "#3fae49" }
	local g = rgb(greens[r:NextInteger(1, 3)])
	part(parent, Vector3.new(1, h, 1), c + Vector3.new(0, h / 2, 0), rgb("#6d4c41"))
	part(parent, Vector3.new(4, 3, 4), c + Vector3.new(0, h + 1.2, 0), g, Enum.Material.Grass)
	part(parent, Vector3.new(2.6, 1.6, 2.6), c + Vector3.new(0, h + 3.2, 0), g, Enum.Material.Grass)
end

local function textSurface(p, face, text, bg)
	local gui = Instance.new("SurfaceGui")
	gui.Face = face
	gui.CanvasSize = Vector2.new(400, 200)
	gui.Parent = p
	local l = Instance.new("TextLabel")
	l.Size = UDim2.fromScale(1, 1)
	l.BackgroundColor3 = bg or Color3.fromRGB(255, 248, 225)
	l.Font = Enum.Font.FredokaOne
	l.TextScaled = true
	l.TextColor3 = Color3.fromRGB(34, 34, 34)
	l.Text = text
	l.Parent = gui
end

-- -------------------------------------------------------------- окружение
local function buildSet(folder, sc, origin, seed)
	local r = rng(seed)
	local setting = sc.setting or "town"
	local night = sc.time == "night"
	local dark = sc.lights == "off" -- «погас свет»: окна и лампы не горят
	local win = night and (dark and "off" or "lit") or "day"
	local groundColor = setting == "city" and "#7f8c8d" or (setting == "room" and "#b08968" or "#4caf50")
	part(folder, Vector3.new(400, 2, 400), origin + Vector3.new(0, -1, 0), rgb(groundColor),
		setting == "room" and Enum.Material.WoodPlanks or (setting == "city" and Enum.Material.Concrete or Enum.Material.Grass))

	if setting == "room" then
		local wall = rgb(sc.wall, "#f3e5ab")
		part(folder, Vector3.new(40, 14, 1), origin + Vector3.new(0, 7, -14), wall)
		part(folder, Vector3.new(1, 14, 40), origin + Vector3.new(-18, 7, 0), wall)
		part(folder, Vector3.new(1, 14, 40), origin + Vector3.new(18, 7, 0), wall)
		part(folder, Vector3.new(40, 1, 40), origin + Vector3.new(0, 14.5, 0), wall)
		part(folder, Vector3.new(6, 3, 3), origin + Vector3.new(-10, 1.5, -10), rgb("#8d6e63"), Enum.Material.Wood)
		part(folder, Vector3.new(4, 5, 0.3), origin + Vector3.new(8, 7, -13.4),
			night and rgb("#1b2546") or rgb("#90caf9"), Enum.Material.Glass)
		local lamp = part(folder, Vector3.new(2, 0.4, 2), origin + Vector3.new(0, 14, 0),
			dark and rgb("#5a5a5a") or rgb("#fff3c4"), dark and Enum.Material.SmoothPlastic or Enum.Material.Neon)
		if not dark then
			local light = Instance.new("PointLight")
			light.Range = 40
			light.Brightness = night and 1.5 or 0.6
			light.Parent = lamp
		end
		return
	end
	if setting ~= "park" then
		part(folder, Vector3.new(400, 0.2, 10), origin + Vector3.new(0, 0.1, -14), rgb("#37474f"), Enum.Material.Asphalt)
		local x = -196
		while x < 196 do
			part(folder, Vector3.new(3, 0.25, 0.4), origin + Vector3.new(x, 0.15, -14), rgb("#fdd835"))
			x += 8
		end
	end
	if setting == "town" then
		for i = -5, 5 do
			house(folder, r, origin, i * 15 + r:NextNumber() * 3, -32 - r:NextNumber() * 4, 1, win)
			if r:NextNumber() > 0.4 then tree(folder, r, origin, i * 15 + 7, -22) end
			if r:NextNumber() > 0.35 then house(folder, r, origin, i * 16 + r:NextNumber() * 4, 26 + r:NextNumber() * 6, -1, win) end
		end
	elseif setting == "city" then
		for i = -7, 7 do
			tower(folder, r, origin, i * 15, -34 - r:NextNumber() * 8, 1, win)
			if r:NextNumber() > 0.3 then tower(folder, r, origin, i * 15 + 6, 30 + r:NextNumber() * 10, -1, win) end
		end
	elseif setting == "park" then
		for _ = 1, 40 do
			local x, z = (r:NextNumber() - 0.5) * 160, (r:NextNumber() - 0.5) * 160
			if math.abs(x) > 12 or math.abs(z) > 12 then tree(folder, r, origin, x, z) end
		end
		part(folder, Vector3.new(5, 0.5, 1.6), origin + Vector3.new(8, 1.5, -6), rgb("#8d6e63"), Enum.Material.Wood)
		part(folder, Vector3.new(0.4, 1.5, 1.4), origin + Vector3.new(6, 0.75, -6), rgb("#5d4037"), Enum.Material.Wood)
		part(folder, Vector3.new(0.4, 1.5, 1.4), origin + Vector3.new(10, 0.75, -6), rgb("#5d4037"), Enum.Material.Wood)
	end
end

local function buildProp(folder, p, origin)
	local c = origin + Vector3.new(p.x or 0, 0, p.z or 0)
	local t = p.type
	if t == "coin" then
		local coin = part(folder, Vector3.new(0.25, 1.8, 1.8), c + Vector3.new(0, 1.6, 0), rgb("#ffd400"), Enum.Material.Neon)
		coin.Shape = Enum.PartType.Cylinder
		coin:SetAttribute("Spin", true)
	elseif t == "crate" then
		part(folder, Vector3.new(2, 2, 2), c + Vector3.new(0, 1, 0), rgb("#a1662f"), Enum.Material.WoodPlanks)
	elseif t == "car" then
		local col = rgb(p.color, "#e53935")
		part(folder, Vector3.new(4, 1.4, 7), c + Vector3.new(0, 1.2, 0), col)
		part(folder, Vector3.new(3.4, 1.2, 3.6), c + Vector3.new(0, 2.5, -0.4), rgb("#bbdefb"), Enum.Material.Glass)
		for _, w in ipairs({ { -2, 2.2 }, { 2, 2.2 }, { -2, -2.2 }, { 2, -2.2 } }) do
			part(folder, Vector3.new(0.6, 1.2, 1.2), c + Vector3.new(w[1], 0.6, w[2]), rgb("#222222"))
		end
	elseif t == "sign" then
		part(folder, Vector3.new(0.4, 4, 0.4), c + Vector3.new(0, 2, 0), rgb("#6d4c41"), Enum.Material.Wood)
		local board = part(folder, Vector3.new(5, 2.5, 0.3), c + Vector3.new(0, 4.6, 0), rgb("#5d4037"), Enum.Material.Wood)
		textSurface(board, Enum.NormalId.Back, p.text or "", rgb(p.color, "#fff8e1"))
	elseif t == "river" then
		-- река поперёк кадра (вдоль оси Z) с полосой x = p.x, ширина p.width
		local w = p.width or 8
		local water = part(folder, Vector3.new(w, 0.3, 400), Vector3.new(c.X, 0.05, origin.Z), rgb(p.color, "#2f7fd8"), Enum.Material.Glass)
		water.Transparency = 0.15
		water.CanCollide = false
		part(folder, Vector3.new(w + 1.5, 0.1, 400), Vector3.new(c.X, 0.02, origin.Z), rgb("#c2a46d"), Enum.Material.Sand)
	elseif t == "portal" then
		local col = rgb(p.color, "#b388ff")
		for k = 0, 15 do
			local a = k / 16 * math.pi * 2
			local seg = part(folder, Vector3.new(1.3, 1.3, 0.6), c + Vector3.new(math.cos(a) * 3, 3.5 + math.sin(a) * 3, 0), col, Enum.Material.Neon)
			seg.CFrame = CFrame.new(seg.Position) * CFrame.Angles(0, 0, a)
		end
	end
end

-- -------------------------------------------------------------- актёры
local function describe(a)
	local desc
	local uid = a.userId
	if not uid and a.username then
		local ok, id = pcall(function() return Players:GetUserIdFromNameAsync(a.username) end)
		if ok then uid = id end
	end
	if uid then
		local ok, d = pcall(function() return Players:GetHumanoidDescriptionFromUserId(uid) end)
		if ok then desc = d end
	end
	if not desc then
		desc = Instance.new("HumanoidDescription")
		local skin = rgb(a.skin, "#f5cd30")
		desc.HeadColor = skin
		desc.LeftArmColor = skin
		desc.RightArmColor = skin
		desc.TorsoColor = rgb(a.shirt, "#e53935")
		desc.LeftLegColor = rgb(a.pants, "#2c3e50")
		desc.RightLegColor = rgb(a.pants, "#2c3e50")
		if a.shirtId then desc.Shirt = a.shirtId end
		if a.pantsId then desc.Pants = a.pantsId end
		if a.hairId then desc.HairAccessory = tostring(a.hairId) end
		if a.hatId then desc.HatAccessory = tostring(a.hatId) end
		if a.faceId then desc.Face = a.faceId end
	end
	return desc
end

local function blockPiece(model, head, size, offset, color)
	local p = Instance.new("Part")
	p.Size = size
	p.Color = color
	p.Material = Enum.Material.SmoothPlastic
	p.CanCollide = false
	p.Massless = true
	p.CFrame = head.CFrame * CFrame.new(offset)
	p.Parent = model
	local w = Instance.new("WeldConstraint")
	w.Part0 = head
	w.Part1 = p
	w.Parent = p
end

local function billboard(head, text, color, offsetY, scale)
	local g = Instance.new("BillboardGui")
	g.Size = UDim2.fromScale(4 * (scale or 1), 1.4 * (scale or 1))
	g.StudsOffset = Vector3.new(0, offsetY or 2.4, 0)
	g.AlwaysOnTop = true
	g.Parent = head
	local l = Instance.new("TextLabel")
	l.Size = UDim2.fromScale(1, 1)
	l.BackgroundTransparency = 1
	l.Font = Enum.Font.FredokaOne
	l.TextScaled = true
	l.TextColor3 = color
	l.TextStrokeTransparency = 0
	l.TextStrokeColor3 = Color3.new(0, 0, 0)
	l.Text = text
	l.Parent = g
	return g
end

local function spawnActor(folder, a, origin, index)
	local model = Players:CreateHumanoidModelFromDescription(describe(a), Enum.HumanoidRigType.R15)
	model.Name = "Actor" .. index
	local hum = model:FindFirstChildOfClass("Humanoid")
	hum.DisplayDistanceType = Enum.HumanoidDisplayDistanceType.None
	-- без этого актёры спотыкаются друг о друга и падают (FallingDown/Ragdoll), а тень «залезает» на героя (Climbing)
	for _, st in ipairs({ Enum.HumanoidStateType.FallingDown, Enum.HumanoidStateType.Ragdoll,
		Enum.HumanoidStateType.Climbing, Enum.HumanoidStateType.Swimming }) do
		hum:SetStateEnabled(st, false)
	end
	for _, d in ipairs(model:GetDescendants()) do
		if d:IsA("BasePart") then d.CollisionGroup = ACTOR_GROUP end
	end
	local head = model:FindFirstChild("Head")
	if not a.userId and not a.username then
		-- блочные причёска и шляпа, если не заданы ассеты из каталога
		if a.hair and not a.hairId then
			blockPiece(model, head, Vector3.new(1.3, 0.35, 1.3), Vector3.new(0, 0.68, 0), rgb(a.hair))
			blockPiece(model, head, Vector3.new(1.3, 0.7, 0.25), Vector3.new(0, 0.35, 0.55), rgb(a.hair))
		end
		if a.hat and not a.hatId then
			blockPiece(model, head, Vector3.new(1.6, 0.15, 1.6), Vector3.new(0, 0.7, 0), rgb(a.hat))
			blockPiece(model, head, Vector3.new(1.1, 0.7, 1.1), Vector3.new(0, 1.1, 0), rgb(a.hat))
		end
	end
	if a.label then
		billboard(head, tostring(a.label), rgb(a.labelColor, "#ffffff"), 2.6, 1)
	end
	local emoji = EMOJI[a.face or ""]
	if emoji then
		billboard(head, emoji, Color3.new(1, 1, 1), 0.2, 0.55).StudsOffset = Vector3.new(1.6, 0.6, 0)
	end
	-- тень/силуэт (почти чёрный актёр) теряется на тёмном фоне: тонкий светлый контур
	local function lum(hex) local c = rgb(hex, "#888888") return 0.3 * c.R + 0.59 * c.G + 0.11 * c.B end
	if a.outline ~= false and lum(a.skin or "#f5cd30") < 0.15 and lum(a.shirt) < 0.15 then
		local hl = Instance.new("Highlight")
		hl.FillTransparency = 1
		hl.OutlineColor = rgb(a.outlineColor, "#9fb4ff")
		hl.OutlineTransparency = 0.35
		hl.DepthMode = Enum.HighlightDepthMode.Occluded
		hl.Parent = model
	end
	local dir = math.rad(a.dir or 0)
	local pos = origin + Vector3.new(a.x or 0, hum.HipHeight + model.HumanoidRootPart.Size.Y / 2, a.z or 0)
	model:PivotTo(CFrame.lookAt(pos, pos + Vector3.new(math.sin(dir), 0, math.cos(dir))))
	model.HumanoidRootPart.Anchored = true
	model.Parent = folder
	return model
end

local function play(model, a, duration)
	local hum = model:FindFirstChildOfClass("Humanoid")
	local animator = hum:FindFirstChildOfClass("Animator") or Instance.new("Animator", hum)
	local action = a.action or "idle"
	local rootPart = model.HumanoidRootPart
	local function track(name, looped, speed)
		local anim = Instance.new("Animation")
		anim.AnimationId = ANIM[name] or ANIM.idle
		local tr = animator:LoadAnimation(anim)
		tr.Looped = looped
		tr:Play(0.1)
		if speed then tr:AdjustSpeed(speed) end
		return tr
	end
	if action == "walk" or action == "run" then
		local speed = a.speed or (action == "run" and 18 or 9)
		if speed < 6 then speed = speed * 3 end -- скорость из blocky-историй (3D-движок) → студы/с
		rootPart.Anchored = false
		pcall(function() rootPart:SetNetworkOwner(nil) end) -- у закреплённой детали вызов падает, поэтому после Anchored = false
		hum.WalkSpeed = speed
		local dirv = rootPart.CFrame.LookVector
		hum:MoveTo(rootPart.Position + dirv * speed * duration)
		track(action, true, speed / (action == "run" and 16 or 10))
	elseif action == "jump" then
		rootPart.Anchored = false
		pcall(function() rootPart:SetNetworkOwner(nil) end)
		track("jump", true)
		task.spawn(function()
			local t0 = os.clock()
			while os.clock() - t0 < duration - 0.3 do
				hum.Jump = true
				task.wait(0.9)
			end
		end)
	elseif action == "fall" then
		track("fall", true)
		task.delay(0.3, function()
			local cf = rootPart.CFrame
			model:PivotTo(cf * CFrame.new(0, -1.8, 0) * CFrame.Angles(-math.pi / 2, 0, 0))
		end)
	elseif action == "sit" then
		track("sit", true)
		model:PivotTo(rootPart.CFrame * CFrame.new(0, -1.3, 0))
	elseif action == "sad" or action == "shock" or action == "neutral" then
		track("idle", true, action == "shock" and 2.5 or 0.6)
	else
		track(action, true)
	end
end

-- -------------------------------------------------------------- освещение
local SKY = {
	day = { clock = 14, ambient = Color3.fromRGB(140, 140, 140), bright = 2.2 },
	sunset = { clock = 17.6, ambient = Color3.fromRGB(150, 110, 90), bright = 1.8, tint = Color3.fromRGB(255, 214, 178) },
	night = { clock = 0, ambient = Color3.fromRGB(70, 80, 120), bright = 0.6 },
}
-- тёплый/холодный оттенок кадра под время суток (в Roblox закат по одному ClockTime выходит синим)
local grade = Lighting:FindFirstChild("StoryGrade") or Instance.new("ColorCorrectionEffect")
grade.Name = "StoryGrade"
grade.Parent = Lighting
if not Lighting:FindFirstChildOfClass("BloomEffect") then
	local b = Instance.new("BloomEffect")
	b.Intensity = 0.4
	b.Size = 24
	b.Threshold = 0.9
	b.Parent = Lighting
end
-- туман сцены ("fog": true) — через Atmosphere: при ней старые Lighting.Fog* не работают
local atmo = Lighting:FindFirstChildOfClass("Atmosphere") or Instance.new("Atmosphere")
atmo.Parent = Lighting
local ATMO = { density = atmo.Density, haze = atmo.Haze, color = atmo.Color, decay = atmo.Decay }
local function setScene(sc)
	local s = SKY[sc.time] or SKY.day
	Lighting.ClockTime = s.clock
	local amb = s.ambient
	if sc.setting == "room" and sc.time ~= "night" then amb = Color3.fromRGB(175, 150, 120) end -- под крышей солнца нет: без тёплого света пол серый
	if sc.lights == "off" then amb = amb:Lerp(Color3.new(0, 0, 0), 0.35) end
	Lighting.Ambient = amb
	Lighting.OutdoorAmbient = amb
	Lighting.Brightness = s.bright
	grade.TintColor = s.tint or Color3.new(1, 1, 1)
	grade.Saturation = sc.time == "sunset" and 0.15 or 0
	if sc.fog then
		atmo.Density = 0.72
		atmo.Haze = 3
		atmo.Color = sc.time == "night" and Color3.fromRGB(70, 78, 100) or Color3.fromRGB(200, 205, 215)
		atmo.Decay = atmo.Color
	else
		atmo.Density, atmo.Haze, atmo.Color, atmo.Decay = ATMO.density, ATMO.haze, ATMO.color, ATMO.decay
	end
end

-- -------------------------------------------------------------- сборка и таймлайн
local scenes = {}
for i, sc in ipairs(STORY.scenes) do
	local origin = Vector3.new(i * SPACING, 0, 0)
	local folder = Instance.new("Folder")
	folder.Name = "Scene" .. i
	folder:SetAttribute("OriginX", origin.X)
	folder.Parent = root
	buildSet(folder, sc, origin, (STORY.seed or 7) * 100 + (sc.seed or i))
	for _, p in ipairs(sc.props or {}) do buildProp(folder, p, origin) end
	local actors = Instance.new("Folder")
	actors.Name = "Actors"
	actors.Parent = folder
	local models = {}
	for k, a in ipairs(sc.actors or {}) do
		models[k] = spawnActor(actors, a, origin, k - 1)
	end
	scenes[i] = { sc = sc, models = models }
end
-- стандартные Baseplate/SpawnLocation шаблона лежат на той же высоте, что и земля сцен (мерцание, сетка в кадре)
for _, name in ipairs({ "Baseplate", "SpawnLocation" }) do
	local p = workspace:FindFirstChild(name)
	if p then p.Parent = nil end -- только в этом запуске Play, в файле места они остаются
end
print(("[Story] собрано сцен: %d. Ждём игрока…"):format(#scenes))

local spinning = {}
for _, d in ipairs(root:GetDescendants()) do
	if d:IsA("BasePart") and d:GetAttribute("Spin") then table.insert(spinning, d) end
end
RunService.Heartbeat:Connect(function(dt)
	for _, d in ipairs(spinning) do
		d.CFrame = CFrame.Angles(0, dt * 3, 0) * (d.CFrame - d.Position) + d.Position
	end
end)

local function startStory()
	workspace:SetAttribute("StoryShot", 0)
	task.wait(STORY.leadIn or 3) -- зелёный экран: метка синхронизации для записи
	for i, s in ipairs(scenes) do
		setScene(s.sc)
		for k, m in ipairs(s.models) do play(m, s.sc.actors[k], s.sc.duration) end
		workspace:SetAttribute("StoryShot", i)
		task.wait(s.sc.duration)
	end
	workspace:SetAttribute("StoryShot", #scenes + 1)
	print("[Story] конец истории")
end

if #Players:GetPlayers() == 0 then Players.PlayerAdded:Wait() end
task.wait(1)
startStory()

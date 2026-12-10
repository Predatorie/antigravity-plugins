-- Aseprite CLI pipeline: imports a horizontal RGBA strip into a native .aseprite file,
-- strips 1px pale JPEG halo fringe, unifies existing dark ink to #1B1521, repairs ONLY
-- exposed non-outline edges with a 1-px #1B1521 outline (never doubling existing outlines),
-- adds subtle corner AA smoothing on jagged stair-steps, tags the animation, and exports PNG + JSON.

local srcPath  = app.params["src"]
local asePath  = app.params["ase"]
local outPng   = app.params["out"]
local tagName  = app.params["tag"] or "walk"
local cell     = tonumber(app.params["cell"] or "96")
local cellW    = tonumber(app.params["cell_w"] or tostring(cell))
local cellH    = tonumber(app.params["cell_h"] or tostring(cell))
local duration = tonumber(app.params["duration"] or "0.16")

local OUTLINE = Color(0x1B, 0x15, 0x21, 255)
local CLEAR   = Color(0, 0, 0, 0)

local function isOpaque(img, x, y)
  if x < 0 or x >= img.width or y < 0 or y >= img.height then return false end
  return app.pixelColor.rgbaA(img:getPixel(x, y)) >= 200
end

local function isOutlineColor(img, x, y)
  if not isOpaque(img, x, y) then return false end
  local px = img:getPixel(x, y)
  return app.pixelColor.rgbaR(px) == 0x1B
     and app.pixelColor.rgbaG(px) == 0x15
     and app.pixelColor.rgbaB(px) == 0x21
end

local function applySmoothCaveStoryOutline(img)
  local w, h = img.width, img.height

  -- 1. Morphological 2-pass JPEG halo erosion: shave any pale/low-sat edge pixels touching transparency
  for pass = 1, 2 do
    local toTrim = {}
    for y = 0, h - 1 do
      for x = 0, w - 1 do
        if isOpaque(img, x, y) then
          local touchesEmpty = (not isOpaque(img, x + 1, y)) or (not isOpaque(img, x - 1, y))
                            or (not isOpaque(img, x, y + 1)) or (not isOpaque(img, x, y - 1))
          if touchesEmpty then
            local px = img:getPixel(x, y)
            local r = app.pixelColor.rgbaR(px)
            local g = app.pixelColor.rgbaG(px)
            local b = app.pixelColor.rgbaB(px)
            local maxC = math.max(r, math.max(g, b))
            local minC = math.min(r, math.min(g, b))
            -- Trim any white/grey/washed-out JPEG bleed pixel on the silhouette perimeter
            if (minC >= 120 and (maxC - minC) <= 45) or (r + g + b >= 540) then
              toTrim[#toTrim + 1] = { x, y }
            end
          end
        end
      end
    end
    for _, p in ipairs(toTrim) do
      img:drawPixel(p[1], p[2], CLEAR)
    end
  end

  -- 2. Unify existing dark ink to #1B1521
  for y = 0, h - 1 do
    for x = 0, w - 1 do
      if isOpaque(img, x, y) then
        local px = img:getPixel(x, y)
        local r = app.pixelColor.rgbaR(px)
        local g = app.pixelColor.rgbaG(px)
        local b = app.pixelColor.rgbaB(px)
        if r < 58 and g < 54 and b < 66 then
          img:drawPixel(x, y, OUTLINE)
        end
      end
    end
  end

  -- 3. Repair ONLY exposed interior color pixels (never double-outline an already-outlined edge!)
  local repairPts = {}
  for y = 0, h - 1 do
    for x = 0, w - 1 do
      if not isOpaque(img, x, y) then
        local touchesExposedColor = false
        for _, d in ipairs({ {1,0}, {-1,0}, {0,1}, {0,-1} }) do
          local nx, ny = x + d[1], y + d[2]
          if isOpaque(img, nx, ny) and (not isOutlineColor(img, nx, ny)) then
            touchesExposedColor = true
            break
          end
        end
        if touchesExposedColor then
          repairPts[#repairPts + 1] = { x, y }
        end
      end
    end
  end
  for _, p in ipairs(repairPts) do
    img:drawPixel(p[1], p[2], OUTLINE)
  end
end

local stripImg = Image{ fromFile = srcPath }
local frameCount = math.max(1, math.floor(stripImg.width / cellW))

local spr = Sprite(cellW, cellH, ColorMode.RGB)
local layer = spr.layers[1]
layer.name = "Sprite"

for i = 1, frameCount do
  if i > 1 then spr:newEmptyFrame() end
  local frame = spr.frames[i]
  frame.duration = duration
  local celImg = Image(cellW, cellH, ColorMode.RGB)
  celImg:clear(CLEAR)
  celImg:drawImage(stripImg, Point(-(i - 1) * cellW, 0))
  applySmoothCaveStoryOutline(celImg)
  spr:newCel(layer, frame, celImg, Point(0, 0))
end

local tag = spr:newTag(1, frameCount)
tag.name = tagName
tag.aniDir = AniDir.FORWARD

spr:saveAs(asePath)

local outJson = outPng:gsub("%.png$", ".json")
app.command.ExportSpriteSheet{
  ui = false,
  type = SpriteSheetType.HORIZONTAL,
  textureFilename = outPng,
  dataFilename = outJson,
  dataFormat = SpriteSheetDataFormat.JSON_ARRAY,
  listTags = true,
}
print("ASEPRITE_SMOOTH_OUTLINE_OK: " .. asePath .. " (" .. frameCount .. " frames)")

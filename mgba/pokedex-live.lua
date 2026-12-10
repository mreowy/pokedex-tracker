-- pokedex-live.lua
-- ES: Script para mGBA 0.10 o superior (Herramientas > Scripting > Archivo > Cargar script).
--     Lee la Pokédex y el mapa actual de la RAM mientras juegas y los sirve por HTTP en
--     http://127.0.0.1:8215/dex para que el tracker se actualice solo.
--     Solo escucha en tu propio ordenador (127.0.0.1): nadie de fuera puede conectarse.
-- EN: Script for mGBA 0.10 or newer (Tools > Scripting > File > Load script).
--     Reads the Pokédex and current map from RAM while you play and serves them over HTTP at
--     http://127.0.0.1:8215/dex so the tracker updates by itself.
--     It only listens on your own computer (127.0.0.1): nobody else can connect.

local LANG = "es" -- "es" o/or "en": idioma de los mensajes de la consola / console message language
local PORT = 8215
local EVERY = 30 -- leer la RAM cada 30 fotogramas (medio segundo)

-- Código de juego (3 letras) -> clave del tracker y dónde está SaveBlock2.
-- ptr: dirección donde el juego guarda un puntero a SaveBlock2 (FR/LG y Esmeralda lo mueven por la RAM).
-- fixed: dirección fija de SaveBlock2 (Rubí/Zafiro no lo mueven).
-- verified: probado con la versión USA. Las demás versiones pasan por la comprobación de abajo.
local GAMES = {
  BPR = { key = "rojofuego",  ptr   = 0x0300500C, sb1 = 0x03005008, verified = true },
  BPG = { key = "verdehoja",  ptr   = 0x0300500C, sb1 = 0x03005008, verified = true },
  BPE = { key = "esmeralda",  ptr   = 0x03005D90, sb1 = 0x03005D8C },
  AXV = { key = "rubi",       fixed = 0x02024EA4, sb1fixed = 0x02025734 },
  AXP = { key = "zafiro",     fixed = 0x02024EA4, sb1fixed = 0x02025734 },
}
local OWNED, SEEN, FLAG_BYTES = 0x28, 0x5C, 52 -- struct Pokedex dentro de SaveBlock2
local MAP_GROUP, MAP_NUM = 0x04, 0x05 -- SaveBlock1.location (banco y número del mapa actual)

local state = '{"ok":false,"reason":"sin-juego"}'
local lastLog = ""
local frames = 0

local MSG = {
  es = { unsupported = "Este juego no está soportado (%s)", waiting = "Esperando a que cargues la partida…",
         odd = "Los datos no cuadran en esta versión (%s). Prueba con la ROM USA.", status = "%s: %d capturados, %d vistos, mapa %s",
         port = "No se pudo abrir el puerto %d: %s. Si ya cargaste el script antes, reinicia mGBA.", listenErr = "Error al escuchar: %s",
         ready = "Escuchando en http://127.0.0.1:%d/dex  ¡A capturar!" },
  en = { unsupported = "This game is not supported (%s)", waiting = "Waiting for you to load your save…",
         odd = "The data doesn't add up for this version (%s). Try the USA ROM.", status = "%s: %d caught, %d seen, map %s",
         port = "Couldn't open port %d: %s. If you already loaded the script, restart mGBA.", listenErr = "Error while listening: %s",
         ready = "Listening on http://127.0.0.1:%d/dex  Gotta catch 'em all!" },
}
local function M(key, ...) return string.format((MSG[LANG] or MSG.en)[key], ...) end

local function log(msg)
  if msg ~= lastLog then console:log("[Pokédex] " .. msg); lastLog = msg end
end

local function bits(str)
  local out = {}
  for i = 1, #str do
    local b = str:byte(i)
    for bit = 0, 7 do
      if (b >> bit) & 1 == 1 then out[#out + 1] = (i - 1) * 8 + bit + 1 end
    end
  end
  return out
end

local function inEWRAM(a) return a >= 0x02000000 and a < 0x02040000 - 0x100 end

local function readDex()
  if not emu then return '{"ok":false,"reason":"sin-juego"}' end
  local code = emu:getGameCode() or ""
  local id = code:match("(%u%u%u)%u$") -- "AGB-BPRE" -> "BPR", la última letra es el idioma
  local lang = code:sub(-1)
  local g = id and GAMES[id]
  if not g then
    log(M("unsupported", code))
    return string.format('{"ok":false,"reason":"no-soportado","code":"%s"}', code:gsub('[^%w%-]', ''))
  end
  local base = g.fixed or emu:read32(g.ptr)
  if not inEWRAM(base) then
    log(M("waiting"))
    return string.format('{"ok":false,"reason":"sin-partida","code":"%s","game":"%s"}', code, g.key)
  end
  local owned = emu:readRange(base + OWNED, FLAG_BYTES)
  local seen = emu:readRange(base + SEEN, FLAG_BYTES)
  -- Comprobación: todo lo capturado tiene que estar también visto. Si no, la dirección no es la buena.
  local valid = true
  for i = 1, FLAG_BYTES do
    local o, s = owned:byte(i), seen:byte(i)
    if o & s ~= o then valid = false break end
  end
  local c, v = bits(owned), bits(seen)
  for i = #c, 1, -1 do if c[i] > 386 then table.remove(c, i) end end
  for i = #v, 1, -1 do if v[i] > 386 then table.remove(v, i) end end
  if not valid then
    log(M("odd", code))
    return string.format('{"ok":false,"reason":"datos-raros","code":"%s","game":"%s"}', code, g.key)
  end
  local map = "null"
  local sb1 = g.sb1fixed or (g.sb1 and emu:read32(g.sb1))
  if sb1 and inEWRAM(sb1) then
    map = string.format('[%d,%d]', emu:read8(sb1 + MAP_GROUP), emu:read8(sb1 + MAP_NUM))
  end
  log(M("status", g.key, #c, #v, map))
  return string.format('{"ok":true,"code":"%s","lang":"%s","game":"%s","verified":%s,"map":%s,"caught":[%s],"seen":[%s]}',
    code, lang, g.key, (g.verified and lang == "E") and "true" or "false", map,
    table.concat(c, ","), table.concat(v, ","))
end

local HEAD = "Access-Control-Allow-Origin: *\r\n" ..
  "Access-Control-Allow-Methods: GET, OPTIONS\r\n" ..
  "Access-Control-Allow-Headers: *\r\n" ..
  "Access-Control-Allow-Private-Network: true\r\n" ..
  "Cache-Control: no-store\r\nConnection: close\r\n"

local clients = {}

local function drop(c)
  clients[c] = nil
  pcall(function() c:close() end)
end

local function respond(c, req)
  local method, path = req:match("^(%u+) (%S+)")
  local res
  if method == "OPTIONS" then
    res = "HTTP/1.1 204 No Content\r\n" .. HEAD .. "Content-Length: 0\r\n\r\n"
  elseif method == "GET" and path and path:match("^/dex") then
    res = "HTTP/1.1 200 OK\r\n" .. HEAD .. "Content-Type: application/json; charset=utf-8\r\n" ..
      "Content-Length: " .. #state .. "\r\n\r\n" .. state
  else
    local body = "Pokedex live: pide /dex"
    res = "HTTP/1.1 404 Not Found\r\n" .. HEAD .. "Content-Type: text/plain\r\nContent-Length: " .. #body .. "\r\n\r\n" .. body
  end
  c:send(res)
end

local server, err = socket.bind("127.0.0.1", PORT)
if not server then
  console:log("[Pokédex] " .. M("port", PORT, tostring(socket.ERRORS[err] or err)))
  return
end
local ok, lerr = server:listen(8)
if lerr then
  console:log("[Pokédex] " .. M("listenErr", tostring(socket.ERRORS[lerr] or lerr)))
  return
end

server:add("received", function()
  local c = server:accept()
  if not c then return end
  local entry = { buf = "" }
  clients[c] = entry
  c:add("received", function()
    local data = c:receive(4096)
    if not data then drop(c) return end
    entry.buf = entry.buf .. data
    if entry.buf:find("\r\n\r\n", 1, true) then
      respond(c, entry.buf)
      drop(c)
    elseif #entry.buf > 16384 then
      drop(c)
    end
  end)
  c:add("error", function() drop(c) end)
end)

pokedexFrameCb = callbacks:add("frame", function()
  frames = frames + 1
  if frames % EVERY == 0 then
    local okr, res = pcall(readDex)
    state = okr and res or '{"ok":false,"reason":"error"}'
  end
end)
pokedexResetCb = callbacks:add("reset", function() local okr, res = pcall(readDex); if okr then state = res end end)
pokedexServer = server -- referencia global para que no se recoja como basura

console:log("[Pokédex] " .. M("ready", PORT))

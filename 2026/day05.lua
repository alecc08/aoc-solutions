#!/usr/bin/env lua
-- Advent of Code 2026 - day 5 (Lua)
-- p1: three BFS layers from 0, no cap. p2: the full closure, capped at four digits.
-- Constraint: Lua 5.4 only - no libraries, one table used as a set, integer arithmetic
local data = io.read("*a")

local buttons = {}
for tok in data:gmatch("%[([^%]]*)%]") do buttons[#buttons + 1] = tok end

-- One button press. `oct` reads the octal digits back as a decimal number, which is
-- exactly what the screen shows.
local function step(v, b)
  if b == "oct" then return tonumber(string.format("%o", v)) end
  if b == "bksp" then return math.floor(v / 10) end
  local head = b:sub(1, 1)
  if head == "*" then return v * tonumber(b:sub(2)) end
  if head == "/" then return math.floor(v / tonumber(b:sub(2))) end
  local from, to = b:match("^(.-)->(.*)$")
  if from then
    local replaced = (tostring(v)):gsub(from, to)   -- gsub returns (string, count): keep the string
    return tonumber(replaced)
  end
  return tonumber(tostring(v) .. b)
end

local function sum(set)
  local total = 0
  for v in pairs(set) do total = total + v end
  return total
end

local function part1()
  local seen, cur = { [0] = true }, { [0] = true }
  for _ = 1, 3 do
    local next_layer = {}
    for v in pairs(cur) do
      for _, b in ipairs(buttons) do
        local nv = step(v, b)
        seen[nv] = true
        next_layer[nv] = true
      end
    end
    cur = next_layer
  end
  return sum(seen)
end

local function part2()
  local seen, queue, head = { [0] = true }, { 0 }, 1
  while head <= #queue do
    local v = queue[head]
    head = head + 1
    for _, b in ipairs(buttons) do
      local nv = step(v, b)
      if nv < 10000 and not seen[nv] then     -- four-digit safety: the button does nothing
        seen[nv] = true
        queue[#queue + 1] = nv
      end
    end
  end
  return sum(seen)
end

print(part1())
print(part2())

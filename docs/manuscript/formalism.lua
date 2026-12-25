-- formalism.lua — resolve the definition and proposition formalisms.
--
-- Figures, tables, equations and sections are numbered by pandoc-crossref.
-- It leaves `[@def:...]` and `[@prop:...]` citations untouched, so this filter
-- numbers the corresponding fenced Divs in document order and replaces those
-- citations with "Definition N" / "Proposition N" links.

local labels = {}
local counters = { definition = 0, proposition = 0 }
local names = { definition = "Definition", proposition = "Proposition" }

local function register_div(div)
  local kind = nil
  if div.classes:includes("definition") then
    kind = "definition"
  elseif div.classes:includes("proposition") then
    kind = "proposition"
  end
  if kind and div.identifier ~= "" and labels[div.identifier] == nil then
    counters[kind] = counters[kind] + 1
    labels[div.identifier] = { kind = kind, number = counters[kind] }
  end
  return div
end

local function format_div(div)
  local info = labels[div.identifier]
  if info == nil then
    return div
  end
  local title = div.attributes["title"] or ""
  local heading = names[info.kind] .. " " .. info.number
  local content = {}
  local label = pandoc.Strong({ pandoc.Str(heading .. ".") })
  if title ~= "" then
    table.insert(content, pandoc.Para({ label, pandoc.Space(), pandoc.Str(title) }))
  else
    table.insert(content, pandoc.Para({ label }))
  end
  for _, block in ipairs(div.content) do
    table.insert(content, block)
  end
  return pandoc.Div(content, div.attr)
end

local function replace_cite(cite)
  if #cite.citations ~= 1 then
    return nil
  end
  local id = cite.citations[1].id
  local info = labels[id]
  if info == nil then
    return nil
  end
  local text = names[info.kind] .. " " .. info.number
  return pandoc.Link({ pandoc.Str(text) }, "#" .. id)
end

function Pandoc(doc)
  doc = doc:walk({ Div = register_div })
  doc = doc:walk({ Div = format_div, Cite = replace_cite })
  return doc
end

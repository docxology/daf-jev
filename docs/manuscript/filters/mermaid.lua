local idx = 0
function CodeBlock(el)
  if not el.classes:includes('mermaid') then return nil end
  idx = idx + 1
  local dir = os.getenv('MERMAID_DIR') or '/tmp/pandoc-mermaid'
  os.execute('mkdir -p "' .. dir .. '"')
  local src = dir .. '/fig' .. idx .. '.mmd'
  local out = dir .. '/fig' .. idx .. '.png'
  local f = assert(io.open(src, 'w')); f:write(el.text); f:close()
  os.execute('mmdc -i "' .. src .. '" -o "' .. out .. '" -b transparent -s 2 >/dev/null 2>&1')
  local img = pandoc.Image({pandoc.Str('figure')}, out)
  img.attributes['width'] = '88%'
  img.attributes['height'] = '48%'
  return pandoc.Para({img})
end

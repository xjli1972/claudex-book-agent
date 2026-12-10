-- A paragraph that starts with bold text followed by a soft line break (the Recall check
-- format "**Question?**\nAnswer") gets a hard line break, so the answer starts on its own line.
function Para(el)
  if #el.content >= 2 and el.content[1].t == "Strong" and el.content[2].t == "SoftBreak" then
    el.content[2] = pandoc.LineBreak()
  end
  return el
end

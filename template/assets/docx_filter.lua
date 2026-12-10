-- Word output only. Map the book's callout divs to named Word paragraph styles, keep
-- equation numbers as text at the end of the equation (Word equations cannot hold \tag), and start
-- each H1 on a new page through the reference document's Heading 1 style.
local callout_style = {
  bigidea = "Big Idea", status = "Status Box", note = "Note Box",
  pitfall = "Pitfall Box", tryit = "Try It Box",
}

-- Lists inside a callout become plain paragraphs with a bullet or number, so every line
-- of the box carries the callout's shading and rule.
local function flatten_lists(blocks)
  local out = {}
  for _, b in ipairs(blocks) do
    if b.t == "BulletList" or b.t == "OrderedList" then
      for n, item in ipairs(b.content) do
        local marker = b.t == "BulletList" and "\u{2022}\u{00A0}" or (tostring(n) .. ".\u{00A0}")
        for k, ib in ipairs(item) do
          if (ib.t == "Plain" or ib.t == "Para") then
            local inl = ib.content
            if k == 1 then table.insert(inl, 1, pandoc.Str(marker)) end
            table.insert(out, pandoc.Para(inl))
          else
            table.insert(out, ib)
          end
        end
      end
    else
      table.insert(out, b)
    end
  end
  return out
end

function Div(el)
  for _, cls in ipairs(el.classes) do
    local style = callout_style[cls]
    if style then
      el.content = flatten_lists(el.content)
      el.attributes["custom-style"] = style
      return el
    end
  end
end

function Para(el)
  -- Recall-check answers start on their own line, as in the EPUB.
  if #el.content >= 2 and el.content[1].t == "Strong" and el.content[2].t == "SoftBreak" then
    el.content[2] = pandoc.LineBreak()
  end
  -- A display equation with \tag{N}: drop the tag from the math, append "(N)" as text.
  for i, inline in ipairs(el.content) do
    if inline.t == "Math" and inline.mathtype == "DisplayMath" then
      local tag = inline.text:match("\\tag{([^}]*)}")
      if tag then
        -- Keep the number on the equation's line: append it inside the math as text.
        inline.text = inline.text:gsub("%s*\\tag{[^}]*}", "") .. " \\qquad \\text{(" .. tag .. ")}"
        return el
      end
    end
  end
end

# posting to X and LinkedIn (Claude in Chrome)

Social editors keep their own state. What the DOM shows can differ from what gets posted, and keystrokes that land outside a focused editor trigger site shortcuts. On X that includes like, repost, bookmark, mute, block and new message. Every rule here comes from a failure in a real launch.

## before touching the browser

- The copy lives in a private notes file, with one line per claim saying where it comes from.
- The user approves the copy. "Draft it" and "post it" are separate approvals.
- The video file must be in a folder the session can read: `file_upload` refuses others, so copy it into a session folder first.

## putting text in an editor

1. Click into the editor by its `find` ref.
2. Run a JS guard that throws unless `document.activeElement` is inside that exact editor and the selection's `anchorNode` is inside it (use `browser_batch`, so a throw stops the batch).
3. Put the text on the clipboard with PowerShell `Set-Clipboard`, then press `ctrl+v`. A real paste keeps the editor's state in sync.
4. Read the editor's blocks back and compare them to the file.

Don't:
- Set text by script (`execCommand('insertText')`, synthetic paste events, DOM edits). X's Draft.js showed the right text and then posted a different one: a paragraph was lost and another duplicated.
- Type into an editor you focused with `.focus()` alone. With no caret, the keys are dropped.
- Click by screen coordinates. The composer grows and the buttons move, and one click like that closed the composer and discarded the draft. Use refs.

## X threads

- Post 1: hook, one short solution line, the link, and the video. Then one idea per post, each under 280 characters. Citations go in the posts that use them; the DOI goes in the last post, where X turns it into a link card.
- For each next post: `find` "button labelled exactly 'Add post'" and click that ref. `find` once labelled "Post all" as the plus button, so read the label before clicking. X focuses the new box; run the guard, paste, verify.
- Before saving or posting, compare every editor's text against the file in one JS check, and check the video shows "<file>: Ready".
- Save as draft: Close, then Save. Drafts keep the whole thread and the video. To change the video, open the draft, use "Remove media", click into post 1, upload, then Close and Save.
- After posting, open the live thread and compare each post's text with the file. Links show as t.co; a trailing URL becomes a card.
- With X Premium a post can be edited for about an hour. Deleting is the user's action, so open the page and tell them where to click.

## LinkedIn

- Start a post opens a ProseMirror editor (`.ProseMirror[contenteditable="true"]`), not inside `[role="dialog"]`.
- Pasting collapses blank lines between paragraphs. Restore them by putting the caret at the end of each paragraph, after the guard, and pressing Return in the post. In comments use Shift+Return.
- A link in the text adds a preview card and hides the media button. Dismiss the card, using the button labelled "Dismiss" inside it, before adding the video.
- The Media button creates a file input and opens the system picker, which would block the browser. Patch `HTMLInputElement.prototype.click` so it captures file inputs instead of opening the picker, click Media, `file_upload` into the captured input, confirm with Next in the media editor, then restore the patch.
- Post by the ref of the button labelled exactly "Post". Wait for "Post successful", open "View post", then add comments (a draft can't hold comments): click into the comment box, guard on an aria-label containing "comment", paste, add the blank lines, then click "Comment" by ref.
- Links display as lnkd.in short links, which is normal.

## after posting

Record the live URLs and the time in the notes file. Send the user a screenshot of each live post.

"""Storyboard template. Copy next to the source video, rename (story_<topic>.py), fill from the word timings.
All times are SOURCE seconds. Every list may be empty. Text here is a made-up example."""
DUR = 30.0                      # video length (ffprobe), last frame rendered

# ---- look ------------------------------------------------------------------
# Dim room: keep defaults (cream headlines, build.sh ... dark).
# Bright room: dark headlines + darker accents, and build.sh ... light:
# COLS = {None: (30, 24, 20), 'g': (18, 150, 72), 'r': (214, 40, 62), 'y': (196, 134, 12)}
# STRIKE_COL = (214, 40, 62)
MUSIC = True                    # False = no background music (voice + SFX only)
BREAK = 26.0                    # music: drums drop out here (closing question / brand reveal)

# ---- giant headline BEHIND the speaker's head -------------------------------
# (t_in, t_out, [lines], [(t, colour)], strike_time|None)   colour: 'g' green, 'r' red, 'y' gold, None default
# One short word or number per headline, ONE line (never split a word). Money as '4,777 MLN', '1 MLRD', '17%'.
HEADS = [
    (0.00, 2.40, ['100 MLN'], [], None),
    (2.45, 5.00, ['17%'], [(3.10, 'g')], None),          # turns green at 3.10
    (5.05, 8.00, ['PAYDA'], [(7.20, 'r')], 7.20),         # turns red and gets struck through
]
INTRO_SUB = (-1.0, -0.5, '')    # optional italic yellow line under the first headline: (t_in, t_out, text)

# ---- left stack under the headline ------------------------------------------
BADGES = [                      # tilted pills, one at a time: kind ok (green check) | no (red x) | down (red arrow)
    (3.10, 5.00, 'ok', 'ORTASHA PROCENT'),
    (7.20, 8.00, 'no', 'PAYDA EMES'),
]
TAGS = [                        # yellow labels; several at once stack into a growing list
    (5.40, 8.00, 'Bir jılda'),
]
BULLETS = []                    # (t_in, t_out, slot, text) - small, rarely used; prefer TAGS

# ---- ending ---------------------------------------------------------------
CARD_IN = 26.0                  # profile pill slides up and stays to the end; 999 = no card
CARD_Y = 1660
CARD_NAME = 'Ism Familiya'      # the user gives name, @handle and (optionally) an avatar image
CARD_HANDLE = '@handle'
CARD_AVATAR = None              # path to a square avatar png; None = initials
CTA_ON = False                  # comment-call box above the subtitles - only when the user asks
CTA_Y = 1170
CTA = (27.0, 'Kommentariyada óz pikirińizdi qaldırıń')
# PHONE = (24.0, '+998 90-000-00-00', 'BRAND NAME', (18, 150, 72))   # phone pill under the subtitles
# PHONE_Y = 1640
PANEL = None

# ---- subtitles ----------------------------------------------------------------
# (start, end, text)  *word* = yellow. Corrected spelling, but the words the speaker actually says.
# Cut at speech pauses, max ~45 characters, numbers as digits.
SUBS = [
    (0.00, 2.40, 'Sizde *100 million* pul bar.'),
    (2.45, 5.00, 'Amanat *17 procent* beredi.'),
    (5.05, 8.00, 'Biraq bul taza *payda* emes.'),
]

# ---- camera ------------------------------------------------------------------
FACE = (540, 700)               # speaker's face centre in SOURCE pixels (look at a frame)
CAM = [                         # (cut time, zoom at cut, zoom at next cut, face x on screen 0-1, face y 0-1)
    (0.00, 1.25, 1.30, 0.55, 0.45),     # base framing 1.25 with a slow push
    (2.45, 1.40, 1.42, 0.53, 0.46),     # punch-in on a key number (1.34-1.46), cut in a speech pause
    (5.05, 1.25, 1.27, 0.55, 0.45),
]
SHAKES = [(7.20, 0.35, 8.0)]    # (t, duration, amplitude px) on a hard verdict; amp >= 8 also adds a boom

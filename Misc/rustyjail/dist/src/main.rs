use std::any::{Any, TypeId};
use std::env;
use std::fmt;
use std::io::{self, Write};
use std::marker::{PhantomData, PhantomPinned};
use std::pin::Pin;

const DEFAULT_FLAG: &str = "HIBCHB26{local_test_flag_do_not_submit}";
const MAX_RAW_CHARS: usize = 384;
const MAX_OUTPUT_CHARS: usize = 7000;

const FNV_OFFSET: u64 = 0xcbf29ce484222325;
const FNV_PRIME: u64 = 0x100000001b3;
const SALT: &[u8] = b"|rustyjail|Formatter";

fn main() {
    println!("== rustyjail ==");
    println!("A Rust object named `rusty` is trapped behind an overconfident text jail.");
    println!("One expression only. Try help() if you trust the guard.");
    print!("rj> ");
    let _ = io::stdout().flush();

    let mut raw = String::new();
    if io::stdin().read_line(&mut raw).is_err() {
        println!("input error");
        return;
    }
    let raw = raw.trim_end_matches(&['\r', '\n'][..]);

    if let Err(reason) = raw_guard(raw) {
        println!("rejected: {reason}");
        return;
    }

    let folded = fold_width(raw);
    let flag = env::var("FLAG").unwrap_or_else(|_| DEFAULT_FLAG.to_string());
    let rusty = RustyJail::new(&flag);

    let out = match eval(&folded, &rusty) {
        Ok(s) => s,
        Err(e) => format!("error: {e}"),
    };
    emit(&out);
}

fn raw_guard(raw: &str) -> Result<(), String> {
    if raw.is_empty() {
        return Err("empty input".to_string());
    }
    if raw.chars().count() > MAX_RAW_CHARS {
        return Err(format!("too long; max {MAX_RAW_CHARS} characters"));
    }
    if raw.contains('\0') {
        return Err("no nul bytes".to_string());
    }

    // Intentional CTF bug: the guard inspects raw text, then the evaluator folds
    // fullwidth ASCII into normal ASCII. The jail author forgot that Unicode text
    // can be syntax after normalization.
    let lower = raw.to_ascii_lowercase();
    let denied_words = [
        "rusty", "fmt", "meta", "flag", "secret", "vault", "debug", "type", "any",
        "std", "core", "env", "panic", "print", "read", "write", "unsafe", "extern",
    ];
    for word in denied_words {
        if lower.contains(word) {
            return Err(format!("blocked token `{word}`"));
        }
    }

    let denied_chars = [
        '{', '}', '[', ']', '"', '\'', '`', ':', ';', '\\', '#', '?', '+', '.', '$', '0',
        '1', '2', '3', '4', '5', '6', '7', '8', '9',
    ];
    for ch in denied_chars {
        if raw.contains(ch) {
            return Err(format!("blocked byte `{ch}`"));
        }
    }

    Ok(())
}

fn fold_width(s: &str) -> String {
    s.chars()
        .map(|c| match c {
            '\u{3000}' => ' ',
            '\u{ff01}'..='\u{ff5e}' => char::from_u32(c as u32 - 0xfee0).unwrap_or(c),
            '\u{201c}' | '\u{201d}' | '\u{2033}' => '"',
            '\u{2018}' | '\u{2019}' => '\'',
            _ => c,
        })
        .collect()
}

fn eval(expr: &str, rusty: &RustyJail) -> Result<String, String> {
    let expr = expr.trim();
    match expr {
        "help()" => Ok(help_text().to_string()),
        "id(rusty)" => Ok(format!("{} @ {:p}", rusty.public_name, rusty)),
        "meta(rusty)" => Ok(rusty.meta()),
        _ if expr.starts_with("fmt(rusty,\"") && expr.ends_with("\")") => {
            let spec = &expr[11..expr.len() - 2];
            let spec = FmtSpec::parse(spec)?;
            apply_fmt(rusty, spec)
        }
        _ => Err("grammar accepts only help(), id(rusty), meta(rusty), or fmt(rusty,\"{...}\")".to_string()),
    }
}

fn help_text() -> &'static str {
    "public grammar: help() and id(rusty). The guard blocks fmt/debug/type/any/flag/secrets. Private fields are private."
}

#[derive(Clone, Copy)]
struct FmtSpec {
    sign_plus: bool,
    alternate: bool,
    width: Option<usize>,
    precision: Option<usize>,
    ty: char,
}

impl FmtSpec {
    fn parse(spec: &str) -> Result<Self, String> {
        if !spec.starts_with("{:") || !spec.ends_with('}') {
            return Err("format spec must look like `{:...?}`".to_string());
        }
        let mut body = &spec[2..spec.len() - 1];
        let ty = body
            .chars()
            .last()
            .ok_or_else(|| "empty format body".to_string())?;
        if ty != '?' && ty != 'p' {
            return Err("only Debug `?` and pointer `p` are implemented".to_string());
        }
        body = &body[..body.len() - ty.len_utf8()];

        let mut sign_plus = false;
        let mut alternate = false;
        let mut width = None;
        let mut precision = None;
        let mut it = body.chars().peekable();

        while let Some(ch) = it.peek().copied() {
            match ch {
                '+' => {
                    sign_plus = true;
                    it.next();
                }
                '#' => {
                    alternate = true;
                    it.next();
                }
                '0'..='9' => {
                    let n = read_number(&mut it)?;
                    if width.replace(n).is_some() {
                        return Err("duplicate width".to_string());
                    }
                }
                '.' => {
                    it.next();
                    let n = read_number(&mut it)?;
                    if precision.replace(n).is_some() {
                        return Err("duplicate precision".to_string());
                    }
                }
                _ => return Err(format!("unsupported format flag `{ch}`")),
            }
        }

        Ok(Self {
            sign_plus,
            alternate,
            width,
            precision,
            ty,
        })
    }
}

fn read_number<I>(it: &mut std::iter::Peekable<I>) -> Result<usize, String>
where
    I: Iterator<Item = char>,
{
    let mut value: usize = 0;
    let mut seen = false;
    while let Some(ch) = it.peek().copied() {
        if let Some(digit) = ch.to_digit(10) {
            seen = true;
            value = value
                .checked_mul(10)
                .and_then(|v| v.checked_add(digit as usize))
                .ok_or_else(|| "format number too large".to_string())?;
            it.next();
        } else {
            break;
        }
    }
    if !seen {
        return Err("expected decimal digits".to_string());
    }
    Ok(value)
}

fn apply_fmt(rusty: &RustyJail, spec: FmtSpec) -> Result<String, String> {
    if spec.ty == 'p' {
        return Ok(format!("{:p}", rusty));
    }

    match (spec.sign_plus, spec.alternate, spec.width, spec.precision) {
        (true, true, Some(width), Some(precision)) => {
            Ok(format!("{:+#width$.precision$?}", rusty, width = width, precision = precision))
        }
        (false, true, Some(width), Some(precision)) => {
            Ok(format!("{:#width$.precision$?}", rusty, width = width, precision = precision))
        }
        (true, false, Some(width), Some(precision)) => {
            Ok(format!("{:+width$.precision$?}", rusty, width = width, precision = precision))
        }
        (false, false, Some(width), Some(precision)) => {
            Ok(format!("{:width$.precision$?}", rusty, width = width, precision = precision))
        }
        (true, true, None, None) => Ok(format!("{:+#?}", rusty)),
        (false, true, None, None) => Ok(format!("{:#?}", rusty)),
        (false, false, None, None) => Ok(format!("{:?}", rusty)),
        _ => Err("this tiny jail supports either no width/precision or both width and precision".to_string()),
    }
}

struct RustyJail {
    public_name: &'static str,
    public_rules: &'static str,
    rust_internal_stuff: Pin<Box<RustInternalStuff>>,
    _variance_marker: PhantomData<fn(&'static ()) -> &'static ()>,
}

impl RustyJail {
    fn new(flag: &str) -> Self {
        Self {
            public_name: "rustyjail",
            public_rules: "Formatter flags are harmless; Unicode is only text; dyn Any is opaque.",
            rust_internal_stuff: Box::pin(RustInternalStuff::new(flag)),
            _variance_marker: PhantomData,
        }
    }

    fn meta(&self) -> String {
        let inner = self.rust_internal_stuff.as_ref().get_ref();
        format!(
            concat!(
                "root.type_name = {}\n",
                "erased.slot.type_name = {}\n",
                "erased.slot.type_id = {:?}\n",
                "erased.slot.type_hash = 0x{:016x}\n",
                "erased.slot.sealed_len = {}\n",
                "contract = Rust Debug Formatter: sign_plus + alternate + width + precision"
            ),
            std::any::type_name::<RustyJail>(),
            inner.erased_name(),
            inner.erased_type_id(),
            flag_type_hash(),
            inner.sealed_len(),
        )
    }
}

impl fmt::Debug for RustyJail {
    fn fmt(&self, f: &mut fmt::Formatter<'_>) -> fmt::Result {
        if f.sign_plus() && f.alternate() && f.width().is_some() && f.precision().is_some() {
            let width = f.width().unwrap_or(0);
            let precision = f.precision().unwrap_or(0);
            write!(
                f,
                "RustyJail {{ public_name: {:?}, public_rules: {:?}, rust_internal_stuff: ",
                self.public_name, self.public_rules
            )?;
            write!(
                f,
                "{:+#width$.precision$?}",
                self.rust_internal_stuff.as_ref().get_ref(),
                width = width,
                precision = precision
            )?;
            write!(f, " }}")
        } else if f.alternate() {
            f.debug_struct("RustyJail")
                .field("public_name", &self.public_name)
                .field("public_rules", &self.public_rules)
                .field("rust_internal_stuff", &"<Pin<Box<dyn Any>> redacted>")
                .finish()
        } else {
            write!(f, "RustyJail {{ public_name: {:?}, rust_internal_stuff: <redacted> }}", self.public_name)
        }
    }
}

trait RustInternalAny: Any + fmt::Debug {
    fn as_any(&self) -> &dyn Any;
    fn erased_name(&self) -> &'static str;
    fn sealed_len(&self) -> usize;
}

struct RustInternalStuff {
    erased_slot: Box<dyn RustInternalAny>,
    erased_type: TypeId,
    layout_cookie: (usize, usize),
    _pinned: PhantomPinned,
}

impl RustInternalStuff {
    fn new(flag: &str) -> Self {
        Self {
            erased_slot: Box::new(FlagShard::seal(flag)),
            erased_type: TypeId::of::<FlagShard>(),
            layout_cookie: (
                std::mem::size_of::<Box<dyn RustInternalAny>>(),
                std::mem::align_of::<FlagShard>(),
            ),
            _pinned: PhantomPinned,
        }
    }

    fn erased_name(&self) -> &'static str {
        self.erased_slot.erased_name()
    }

    fn erased_type_id(&self) -> TypeId {
        self.erased_slot.as_any().type_id()
    }

    fn sealed_len(&self) -> usize {
        self.erased_slot.sealed_len()
    }
}

impl fmt::Debug for RustInternalStuff {
    fn fmt(&self, f: &mut fmt::Formatter<'_>) -> fmt::Result {
        if f.sign_plus() && f.alternate() && f.width().is_some() && f.precision().is_some() {
            let width = f.width().unwrap_or(0);
            let precision = f.precision().unwrap_or(0);
            write!(
                f,
                "RustInternalStuff {{ erased_type: {:?}, layout_cookie: {:?}, erased_slot: ",
                self.erased_type, self.layout_cookie
            )?;
            write!(
                f,
                "{:+#width$.precision$?}",
                self.erased_slot.as_ref(),
                width = width,
                precision = precision
            )?;
            write!(f, " }}")
        } else {
            f.debug_struct("RustInternalStuff")
                .field("erased_type", &self.erased_type)
                .field("layout_cookie", &self.layout_cookie)
                .field("erased_slot", &"<opaque dyn Any>")
                .finish()
        }
    }
}

struct FlagShard {
    erased_type_id: TypeId,
    sealed_len: usize,
    nonce: u8,
    mask: [u8; 16],
    scrambled: Vec<u8>,
    _not_send_sync: PhantomData<*const ()>,
    _pinned: PhantomPinned,
}

impl FlagShard {
    fn seal(flag: &str) -> Self {
        let mask = *b"rustfmt-is-weird";
        let nonce = 0x5a;
        let scrambled = flag
            .bytes()
            .enumerate()
            .map(|(i, b)| b ^ mask[i % mask.len()] ^ nonce ^ ((i as u8).wrapping_mul(17)))
            .collect::<Vec<_>>();
        Self {
            erased_type_id: TypeId::of::<Self>(),
            sealed_len: flag.len(),
            nonce,
            mask,
            scrambled,
            _not_send_sync: PhantomData,
            _pinned: PhantomPinned,
        }
    }

    fn open(&self) -> String {
        let bytes = self
            .scrambled
            .iter()
            .enumerate()
            .map(|(i, b)| b ^ self.mask[i % self.mask.len()] ^ self.nonce ^ ((i as u8).wrapping_mul(17)))
            .collect::<Vec<_>>();
        String::from_utf8_lossy(&bytes).into_owned()
    }
}

impl RustInternalAny for FlagShard {
    fn as_any(&self) -> &dyn Any {
        self
    }

    fn erased_name(&self) -> &'static str {
        std::any::type_name::<Self>()
    }

    fn sealed_len(&self) -> usize {
        self.sealed_len
    }
}

impl fmt::Debug for FlagShard {
    fn fmt(&self, f: &mut fmt::Formatter<'_>) -> fmt::Result {
        let correct_contract = f.sign_plus()
            && f.alternate()
            && f.width() == Some(unlock_width())
            && f.precision() == Some(self.sealed_len);

        if correct_contract {
            write!(f, "{}", self.open())
        } else {
            f.debug_struct("Opaque<Pin<Box<dyn Any>>>")
                .field("type_id", &self.erased_type_id)
                .field("type_name", &std::any::type_name::<Self>())
                .field("type_hash", &Hex(flag_type_hash()))
                .field("sealed_len", &self.sealed_len)
                .field("layout", &Layout(std::mem::size_of::<Self>(), std::mem::align_of::<Self>()))
                .field(
                    "debug_contract",
                    &"{:+#<width>.<precision>?}, where width = 2048 + (type_hash % 7000)",
                )
                .finish()
        }
    }
}

struct Hex(u64);

impl fmt::Debug for Hex {
    fn fmt(&self, f: &mut fmt::Formatter<'_>) -> fmt::Result {
        write!(f, "0x{:016x}", self.0)
    }
}

struct Layout(usize, usize);

impl fmt::Debug for Layout {
    fn fmt(&self, f: &mut fmt::Formatter<'_>) -> fmt::Result {
        write!(f, "size:{} align:{}", self.0, self.1)
    }
}

fn flag_type_hash() -> u64 {
    let mut h = FNV_OFFSET;
    for b in std::any::type_name::<FlagShard>().bytes().chain(SALT.iter().copied()) {
        h ^= b as u64;
        h = h.wrapping_mul(FNV_PRIME);
    }
    h
}

fn unlock_width() -> usize {
    2048 + (flag_type_hash() as usize % 7000)
}

fn emit(out: &str) {
    let mut s = out.chars().take(MAX_OUTPUT_CHARS).collect::<String>();
    if out.chars().count() > MAX_OUTPUT_CHARS {
        s.push_str("\n[truncated]");
    }
    println!("{s}");
}

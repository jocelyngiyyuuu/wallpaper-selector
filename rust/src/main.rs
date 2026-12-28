use std::{env, fs, io::{self, Write}};

fn main() -> io::Result<()> {
    let mut args = env::args_os().skip(1);
    let root = args.next().ok_or(io::ErrorKind::InvalidInput)?;
    let extensions: Vec<_> = args.collect();
    let mut names = Vec::new();
    for entry in fs::read_dir(root)? {
        let entry = entry?;
        let name = entry.file_name().into_string().map_err(|_| io::ErrorKind::InvalidData)?;
        // Use the same final suffix rule as pathlib, including hidden files.
        let Some(dot) = name.rfind('.') else { continue };
        if dot == 0 || !extensions.iter().any(|ext| ext.eq_ignore_ascii_case(std::ffi::OsStr::new(&name[dot..]))) {
            continue;
        }
        if entry.file_type()?.is_file() || entry.path().is_file() {
            names.push(name);
        }
    }
    names.sort_unstable();
    let mut out = io::BufWriter::new(io::stdout().lock());
    for name in names {
        out.write_all(name.as_bytes())?;
        out.write_all(&[0])?;
    }
    out.flush()
}

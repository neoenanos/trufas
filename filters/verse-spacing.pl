# Keep leading/internal runs of 2+ spaces inside ::: verse blocks (pandoc would collapse them).
# Trailing spaces (markdown hard breaks) are left untouched.
if (/^:::\s*\{?\.?verse\b/) { $v = 1; next }
$v = 0 if /^:::/;
s/( {2,})(?=\S)/"\x{a0}" x length($1)/ge if $v;

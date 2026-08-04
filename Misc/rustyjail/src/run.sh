#!/bin/sh
set -eu
export FLAG="${GZCTF_FLAG:-HIBCHB26{local_test_flag_do_not_submit}}"
exec socat -T 20 TCP-LISTEN:31337,reuseaddr,fork EXEC:/app/rustyjail,stderr

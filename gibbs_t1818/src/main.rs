//! gibbs_t1818 solve|score|two < problem > report
//! two off | two PENALTY T0 SWEEPS HOLD GREEDY

use std::io::Read;
use std::process::ExitCode;

fn run() -> Result<(), String> {
    let mode = std::env::args().nth(1).unwrap_or_default();
    let mut input = String::new();
    std::io::stdin().read_to_string(&mut input).map_err(|e| e.to_string())?;
    let (p, sch, state) = gibbs_t1818::parse(&input)?;
    match mode.as_str() {
        "score" => {
            let st = state.ok_or("score needs a state")?;
            let j = p.joint(&gibbs_t1818::Tables::new(&p), &st);
            print!("{}", gibbs_t1818::render(&p, &st, j, 0, 0));
        }
        "solve" => {
            let out = gibbs_t1818::solve(&p, state, sch, |sweep, temp, joint| {
                if sweep % 100 == 0 {
                    eprintln!("sweep {sweep} temp {temp:.3} joint {joint:.1}");
                }
            });
            print!("{}", gibbs_t1818::render(&p, &out.state, out.joint, out.best_sweep, out.greedy_sweeps));
        }
        "two" => {
            let args: Vec<String> = std::env::args().skip(2).collect();
            let sch2 = match args.as_slice() {
                [off] if off == "off" => None,
                [pen, t0, sweeps, hold, greedy] => {
                    let num = |s: &String| s.parse::<f64>().map_err(|_| format!("bad number {s:?}"));
                    let count = |s: &String| s.parse::<usize>().map_err(|_| format!("bad count {s:?}"));
                    Some(gibbs_t1818::two::Schedule2 { penalty: num(pen)?, t0: num(t0)?, sweeps: count(sweeps)?, hold: count(hold)?, greedy: count(greedy)? })
                }
                _ => return Err("usage: gibbs_t1818 two off|PENALTY T0 SWEEPS HOLD GREEDY".into()),
            };
            let seed = sch.seed;
            let one = gibbs_t1818::solve(&p, state, sch, |sweep, temp, joint| {
                if sweep % 100 == 0 {
                    eprintln!("sweep {sweep} temp {temp:.3} joint {joint:.1}");
                }
            });
            let report = gibbs_t1818::render(&p, &one.state, one.joint, one.best_sweep, one.greedy_sweeps);
            match sch2 {
                None => print!("{report}"),
                Some(sch2) => {
                    print!("{}", gibbs_t1818::two::solve(&p, &one.state, sch2, seed, |sweep, temp, joint, two| {
                        if sweep % 20 == 0 {
                            eprintln!("stage 2 sweep {sweep} temp {temp:.3} joint {joint:.1} two-letter units {two}");
                        }
                    }));
                    // stage 1's own values, for comparison
                    for line in report.lines().filter(|l| l.starts_with("joint ") || l.starts_with("letters ")) {
                        println!("one_{line}");
                    }
                }
            }
        }
        _ => return Err("usage: gibbs_t1818 solve|score|two".into()),
    }
    Ok(())
}

fn main() -> ExitCode {
    match run() {
        Ok(()) => ExitCode::SUCCESS,
        Err(e) => {
            eprintln!("gibbs_t1818: {e}");
            ExitCode::FAILURE
        }
    }
}

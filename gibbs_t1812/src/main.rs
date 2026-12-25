//! gibbs_t1812 solve|score < problem > report

use std::io::Read;
use std::process::ExitCode;

fn run() -> Result<(), String> {
    let mode = std::env::args().nth(1).unwrap_or_default();
    let mut input = String::new();
    std::io::stdin().read_to_string(&mut input).map_err(|e| e.to_string())?;
    let (p, sch, state) = gibbs_t1812::parse(&input)?;
    match mode.as_str() {
        "score" => {
            let st = state.ok_or("score needs a state")?;
            let j = p.joint(&gibbs_t1812::Tables::new(&p), &st);
            print!("{}", gibbs_t1812::render(&p, &st, j, 0, 0));
        }
        "solve" => {
            let out = gibbs_t1812::solve(&p, state, sch, |sweep, temp, joint| {
                if sweep % 100 == 0 {
                    eprintln!("sweep {sweep} temp {temp:.3} joint {joint:.1}");
                }
            });
            print!("{}", gibbs_t1812::render(&p, &out.state, out.joint, out.best_sweep, out.greedy_sweeps));
            if sch.replicas > 1 {
                println!("exchange {} {}", out.exchanges.0, out.exchanges.1);
            }
        }
        _ => return Err("usage: gibbs_t1812 solve|score".into()),
    }
    Ok(())
}

fn main() -> ExitCode {
    match run() {
        Ok(()) => ExitCode::SUCCESS,
        Err(e) => {
            eprintln!("gibbs_t1812: {e}");
            ExitCode::FAILURE
        }
    }
}

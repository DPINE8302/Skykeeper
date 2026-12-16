using System;
using System.Collections.Generic;
using System.IO;
using UnityEngine;
using static Skykeeper.Editor.Atlas;

namespace Skykeeper.Editor
{
    static class RouteSurvey
    {
        // Straight planning chords, sampled at <= 2 m horizontally. Exclude gaps from grade.
        public static void Measure(RouteGuide guide, TerrainCollider ground, Atlas atlas)
        {
            var rows = new List<string> { "from,to,mode,chord_m,planned_seconds,max_surface_grade_deg,missing_samples,eye_line_blocked" };
            for (int i = 0; i < atlas.world.legs.Length; i++)
            {
                Leg leg = atlas.world.legs[i];
                Vector3 a = guide.starts[i].position, b = guide.ends[i].position;
                Check(a == atlas.world.sites[leg.start].Position && b == atlas.world.sites[leg.end].Position
                    && guide.modes[i] == leg.mode, "Stale route at " + leg.start);
                float horizontal = Vector3.ProjectOnPlane(b-a, Vector3.up).magnitude;
                int count = Mathf.Max(1, Mathf.CeilToInt(horizontal/2));
                float steepest = 0;
                float? previous = null;
                int gaps = 0;
                bool blocked = false;
                for (int j = 0; j <= count; j++)
                {
                    var p = Vector3.Lerp(a,b,(float)j/count);
                    var ray = new Ray(new Vector3(p.x,1800,p.z),Vector3.down);
                    if (!ground.Raycast(ray,out var hit,2000))
                    {
                        gaps++;
                        previous = null;
                        continue;
                    }
                    if (previous.HasValue && horizontal > 0)
                    {
                        float rise = Mathf.Abs(hit.point.y-previous.Value);
                        steepest = Mathf.Max(steepest, Mathf.Atan2(rise,horizontal/count)*Mathf.Rad2Deg);
                    }
                    previous = hit.point.y;
                    if (hit.point.y > p.y+1.65f) blocked = true;
                }
                float metres = (b-a).magnitude;
                rows.Add(FormattableString.Invariant($"{leg.start},{leg.end},{leg.mode},{metres:F1},{metres/leg.speed:F1},{steepest:F1},{gaps},{blocked}"));
            }
            File.WriteAllLines("Library/RouteSurvey.csv", rows);
        }
    }
}

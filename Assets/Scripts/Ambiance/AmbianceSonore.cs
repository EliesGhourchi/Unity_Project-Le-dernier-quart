using System.Collections;
using System.Collections.Generic;
using UnityEngine;

public class AmbianceSonore : MonoBehaviour
{
    [SerializeField] private CycleJourNuit cycle;
    [Header("Vent")]
    [SerializeField] private AudioSource sourceVent;
    [SerializeField] private AnimationCurve volumeVent;

    [Header("Pluie")]
    [SerializeField] private AudioSource sourcePluie;
    [SerializeField] private AnimationCurve volumePluie;

    // Start is called before the first frame update
    void Start()
    {
        
    }

    // Update is called once per frame
    void Update()
    {
        sourceVent.volume = volumeVent.Evaluate(cycle.Progression);
        sourcePluie.volume = volumePluie.Evaluate(cycle.Progression);
    }
}

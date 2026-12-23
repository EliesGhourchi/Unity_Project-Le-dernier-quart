using System.Collections;
using System.Collections.Generic;
using UnityEngine;

public class ArriveeOrage : MonoBehaviour
{
    [SerializeField] private Transform nuagesOrage;
    [SerializeField] private Transform nuagesCiel;
    [SerializeField] private Vector3 departOrage = new Vector3(-990, 0, 990);

    //deplacement correlé avec la progression du cycle jour nuit
    [SerializeField] private CycleJourNuit cycle;
    [SerializeField] private float debut = 0.3f;

    [SerializeField] private float fin = 0.85f;

    // Start is called before the first frame update
    void Start()
    {
        nuagesOrage.position = departOrage;
    }

    // Update is called once per frame
    void Update()
    {
        float t = Mathf.InverseLerp(debut, fin, cycle.Progression);
        nuagesOrage.position = Vector3.Lerp(departOrage, Vector3.zero, t);
        nuagesCiel.position = Vector3.Lerp(Vector3.zero,-departOrage , t);
        if (t > 0)
        {
            nuagesOrage.gameObject.SetActive(true);
        }else{
            nuagesOrage.gameObject.SetActive(false);
        }

        if (t<1)
        {
            nuagesCiel.gameObject.SetActive(true);
        }else{
            nuagesCiel.gameObject.SetActive(false);
        }
        
    }
}

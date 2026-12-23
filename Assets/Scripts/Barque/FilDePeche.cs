using System.Collections;
using System.Collections.Generic;
using UnityEngine;

public class FilDePeche : MonoBehaviour
{
    [Header("ligne de peche")]
    [SerializeField] private LineRenderer ligne;
    [SerializeField] private Transform hamecon;
    [SerializeField] private Transform[] points;
    [SerializeField] private float longueur=0.5f;
    [SerializeField] private Vector3 vitesseHamecon;
    [SerializeField] private float vitesseDeplacement=0.1f;
    [Header("flotteur")]
    private bool dansEau;
    [SerializeField] private Vector3 pointEau;
    [SerializeField] private float distanceLancer = 3.0f;
    [SerializeField] private float niveauEau = 0.1f;
    //visuel
    private bool mord=false;

    public void Mordre()
    {
        mord=true;
    }

    public void Lancer()
    {
        Vector3 direction = ligne.transform.up;
        direction.y = 0;
        direction.Normalize();
        ligne.transform.up.Normalize();
        pointEau=ligne.transform.position + direction * distanceLancer;
        pointEau.y=niveauEau-0.2f;
        dansEau=true;
    }

    public void Remonter()
    {
        dansEau=false;
        mord=false;
    }

    // Start is called before the first frame update
    void Start()
    {
        
    }

    // Update is called once per frame
    void LateUpdate()
    {
        Vector3 cible;
        hamecon.rotation= Quaternion.identity;
        if (dansEau)
        {
            cible = pointEau;
            if (mord)
            {
                cible.y -= 0.25f + Mathf.Sin(Time.time * 15f) * 0.1f;
            }
        }
        else
        {
            cible = ligne.transform.position + Vector3.down * longueur;

        }
        hamecon.position = Vector3.SmoothDamp(hamecon.position, cible, ref vitesseHamecon, vitesseDeplacement);
        ligne.positionCount = points.Length;
        for(int i = 0; i < points.Length; i++)
        {
            ligne.SetPosition(i, points[i].position);
        }
    }
}

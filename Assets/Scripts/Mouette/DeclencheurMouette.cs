using System.Collections;
using System.Collections.Generic;

using UnityEngine;




public class DeclencheurMouette : MonoBehaviour
{
    [SerializeField] private Animator animMouette;
    [SerializeField] private AmpouleGresille ampoule;
    private bool dejaEnvolee=false; 
    [SerializeField] private float force=0.3f;
    [SerializeField] private float rayon=2f;
    [SerializeField] private Rigidbody rb_Ampoule;
    [SerializeField] private float pousseeAmpoule=1f;
    private Vector3 direction;



    public void OnTriggerEnter(Collider other)
    {
        
        Debug.Log("Entre dans la zone : " + other.name + " / tag : " + other.tag);
        if (other.CompareTag("Porte") && dejaEnvolee==false)
        {
            dejaEnvolee=true;
            animMouette.SetTrigger("Envol");
            ampoule.Crise();
            Collider[] objets = Physics.OverlapSphere(animMouette.transform.position, rayon);
            HashSet<Rigidbody> dejaPousses = new HashSet<Rigidbody>();
            direction=rb_Ampoule.worldCenterOfMass-animMouette.transform.position;
            direction.y = 0;
            direction.Normalize();
            rb_Ampoule.AddForce(direction * pousseeAmpoule, ForceMode.Impulse);
            dejaPousses.Add(rb_Ampoule);
            foreach (Collider c in objets)
            {
                Rigidbody rb = c.attachedRigidbody;
                if(rb!=null && rb.isKinematic == false && !dejaPousses.Contains(rb))
                {
                    dejaPousses.Add(rb);
                    rb.AddExplosionForce(force, animMouette.transform.position, rayon, 0, ForceMode.Impulse);
                }

            }
            
        }
    }
}
